"""No fabricated SKU and no accidental inclusion claims from a pricing page."""
import copy
import importlib.util
import itertools
import json
import unittest
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("feature_license_resolver", PROJECT / "feature_license_resolver.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
DATA = json.loads((PROJECT / "data" / "feature-entitlements-2026-12-30.json").read_text(encoding="utf-8"))


class FeatureLicensingTests(unittest.TestCase):
    def test_graph_validates(self):
        features, offers, sources = mod.validate(DATA)
        self.assertEqual((len(features), len(offers), len(sources)), (5, 10, 6))

    def test_tmf_growth_and_advanced_are_distinct_evidence_paths(self):
        result = mod.resolve(DATA, "TMF APIs", "communications")
        self.assertEqual({p["offer_id"] for p in result["results"][0]["paths"]},
                         {"offer-comms-growth", "offer-comms-advanced"})
        self.assertTrue(all(p["relation"] == "INCLUDED_IN_EDITION" for p in result["results"][0]["paths"]))
        self.assertEqual(result["sku_count"], 0)

    def test_advanced_filter(self):
        result = mod.resolve(DATA, "TMF APIs", "communications", "Communications Cloud Advanced")
        self.assertEqual([p["offer_id"] for p in result["results"][0]["paths"]], ["offer-comms-advanced"])

    def test_web_api_professional_is_addon_not_included(self):
        result = mod.resolve(DATA, "Web Services API", "ai-app-dev", "Professional")
        item = result["results"][0]
        self.assertEqual(item["paths"][0]["relation"], "AVAILABLE_AS_ADDON")
        self.assertEqual(item["decision_status"], "PURCHASE_OPTION_NOT_CONFIRMED")
        self.assertEqual(item["paths"][0]["billing"]["billing_cadence"], "UNKNOWN")

    def test_web_api_enterprise_is_included_in_edition_not_customer_verified(self):
        item = mod.resolve(DATA, "Web Services API", "ai-app-dev", "Enterprise")["results"][0]
        self.assertEqual(item["paths"][0]["relation"], "INCLUDED_IN_EDITION")
        self.assertEqual(item["decision_status"], "INCLUDED_IN_EDITION_NOT_CUSTOMER_VERIFIED")

    def test_cpq_not_silently_equate_revenue_and_communications(self):
        revenue = mod.resolve(DATA, "CPQ", "sales")
        telecom = mod.resolve(DATA, "CPQ", "communications")
        self.assertEqual([r["feature_id"] for r in revenue["results"]], ["feature-revenue-cpq"])
        self.assertEqual([r["feature_id"] for r in telecom["results"]], ["feature-industries-cpq"])
        self.assertEqual([p["offer_id"] for p in telecom["results"][0]["paths"] if p["relation"] == "INCLUDED_IN_EDITION"],
                         ["offer-comms-advanced"])
        self.assertNotIn("offer-comms-advanced", [p["offer_id"] for p in revenue["results"][0]["paths"]])

    def test_industries_cpq_and_bss_suite_are_not_offered_with_growth(self):
        for feature in ("Industries CPQ", "B2B EPC"):
            growth = mod.resolve(DATA, feature, edition="Communications Cloud Growth")["results"][0]
            advanced = mod.resolve(DATA, feature, edition="Communications Cloud Advanced")["results"][0]
            self.assertEqual([p["relation"] for p in growth["paths"]], ["NOT_AVAILABLE_IN_EDITION"])
            self.assertEqual(growth["decision_status"], "NOT_AVAILABLE_IN_EDITION_PER_PUBLIC_SOURCE")
            self.assertEqual(len(advanced["paths"]), 1)

    def _held(self, feature, *offers, verification="SELF_REPORTED", edition=None):
        inv = {"holdings": [{"offer_id": o, "verification": verification, "evidence_ref": "private:test"} for o in offers]}
        return mod.resolve(DATA, feature, edition=edition, inventory=inv)["results"][0]["decision_status"]

    def test_held_growth_edition_is_told_feature_is_not_available(self):
        for feature in ("Industries CPQ", "B2B EPC"):
            for verification in ("SELF_REPORTED", "CONTRACT_VERIFIED"):
                self.assertEqual(self._held(feature, "offer-comms-growth", verification=verification),
                                 "NOT_AVAILABLE_IN_HELD_EDITION_PER_PUBLIC_SOURCE")

    def test_eligible_edition_or_no_edition_keeps_purchase_option(self):
        self.assertEqual(self._held("B2B EPC", "offer-comms-advanced"), "PURCHASE_OPTION_NOT_CONFIRMED")
        self.assertEqual(self._held("B2B EPC", "offer-comms-growth", "offer-comms-advanced"), "PURCHASE_OPTION_NOT_CONFIRMED")
        self.assertEqual(self._held("B2B EPC"), "PURCHASE_OPTION_NOT_CONFIRMED")
        self.assertEqual(self._held("Industries CPQ", "offer-comms-growth", "offer-comms-advanced"),
                         "SELF_REPORTED_HOLDING_TECHNICAL_CHECK_REQUIRED")

    def test_self_reported_addon_is_recognised_but_not_confirmed(self):
        self.assertEqual(self._held("B2B EPC", "offer-comms-b2b-bss"), "SELF_REPORTED_ADDON_TECHNICAL_CHECK_REQUIRED")
        self.assertEqual(self._held("B2B EPC", "offer-comms-b2b-bss", verification="CONTRACT_VERIFIED"),
                         "ADDON_PURCHASE_CONFIRMED_TECHNICAL_CHECK_REQUIRED")

    def test_edition_filter_does_not_hide_holdings(self):
        growth, advanced = "Communications Cloud Growth", "Communications Cloud Advanced"
        contract = {"verification": "CONTRACT_VERIFIED"}
        self.assertEqual(self._held("B2B EPC", "offer-comms-b2b-bss", edition=growth, **contract),
                         "ADDON_PURCHASE_CONFIRMED_TECHNICAL_CHECK_REQUIRED")
        self.assertEqual(self._held("B2B EPC", "offer-comms-growth", edition=advanced, **contract),
                         "NOT_AVAILABLE_IN_HELD_EDITION_PER_PUBLIC_SOURCE")
        self.assertEqual(self._held("TMF APIs", "offer-comms-advanced", edition=growth, **contract),
                         "COMMERCIAL_PATH_INCLUDED_TECHNICAL_CHECK_REQUIRED")

    def test_edition_filter_never_changes_the_answer_about_relevant_holdings(self):
        """If any held offer appears on a path for the feature, the filter must not change decision_status."""
        offers = [o["id"] for o in DATA["offers"]]
        editions = [o["id"] for o in DATA["offers"] if o["type"] == "EDITION"]
        levels = ("SELF_REPORTED", "CONTRACT_VERIFIED")
        inventories = [((a, v),) for a in offers for v in levels]
        inventories += [((a, v), (b, w)) for a, b in itertools.combinations(offers, 2) for v in levels for w in levels]
        checked = 0
        for feature in DATA["features"]:
            relevant = {o for p in DATA["feature_entitlement_paths"] if p["feature_id"] == feature["id"]
                        for o in (p["offer_id"], *p.get("eligible_offer_ids", []))}
            for held in inventories:
                if not relevant & {o for o, _ in held}:
                    continue
                inv = {"holdings": [{"offer_id": o, "verification": v, "evidence_ref": "private:test"} for o, v in held]}
                expected = mod.resolve(DATA, feature["id"], inventory=inv)["results"][0]["decision_status"]
                for edition in editions:
                    actual = mod.resolve(DATA, feature["id"], edition=edition, inventory=inv)["results"][0]["decision_status"]
                    self.assertEqual(actual, expected, (feature["id"], held, edition))
                    checked += 1
        self.assertGreater(checked, 1000)

    def test_edition_filter_is_ignored_for_holdings_with_conflicted_or_unverified_paths(self):
        editions = [o["id"] for o in DATA["offers"] if o["type"] == "EDITION"]
        for index, original in enumerate(DATA["feature_entitlement_paths"]):
            feature = original["feature_id"]
            relevant = {o for p in DATA["feature_entitlement_paths"] if p["feature_id"] == feature
                        for o in (p["offer_id"], *p.get("eligible_offer_ids", []))}
            for verification in ("CONFLICTED", "UNVERIFIED"):
                d = copy.deepcopy(DATA)
                d["feature_entitlement_paths"][index]["verification"] = verification
                for offer in sorted(relevant):
                    inv = {"holdings": [{"offer_id": offer, "verification": "CONTRACT_VERIFIED", "evidence_ref": "private:test"}]}
                    answers = {mod.resolve(d, feature, edition=e, inventory=inv)["results"][0]["decision_status"]
                               for e in [None, *editions]}
                    self.assertEqual(len(answers), 1, (original["id"], verification, offer, answers))

    def test_conflict_counts_only_when_it_concerns_the_holding(self):
        d = copy.deepcopy(DATA)
        for path in d["feature_entitlement_paths"]:
            if path["id"] in ("path-web-services-api-addon", "path-b2b-catalog-bss-addon"):
                path["verification"] = "CONFLICTED"
        def held(feature, offer):
            inv = {"holdings": [{"offer_id": offer, "verification": "CONTRACT_VERIFIED", "evidence_ref": "private:test"}]}
            return mod.resolve(d, feature, inventory=inv)["results"][0]["decision_status"]
        both = {"holdings": [{"offer_id": o, "verification": v, "evidence_ref": "private:test"} for o, v in
                             (("offer-enterprise", "CONTRACT_VERIFIED"), ("offer-professional", "SELF_REPORTED"))]}
        self.assertEqual(mod.resolve(d, "Web Services API", inventory=both)["results"][0]["decision_status"],
                         "COMMERCIAL_PATH_INCLUDED_TECHNICAL_CHECK_REQUIRED")
        self.assertEqual(held("Web Services API", "addon-web-services-api"), "CONFLICTED")
        disputed = copy.deepcopy(DATA)
        same = next(p for p in disputed["feature_entitlement_paths"] if p["id"] == "path-web-services-enterprise")
        disputed["feature_entitlement_paths"].append({**same, "id": "path-disputed", "verification": "CONFLICTED"})
        self.assertEqual(mod.resolve(disputed, "Web Services API", inventory=both)["results"][0]["decision_status"], "CONFLICTED")
        self.assertEqual(held("Web Services API", "offer-enterprise"), "COMMERCIAL_PATH_INCLUDED_TECHNICAL_CHECK_REQUIRED")
        self.assertEqual(held("Web Services API", "offer-professional"), "CONFLICTED")
        self.assertEqual(held("B2B EPC", "offer-comms-advanced"), "CONFLICTED")
        self.assertEqual(mod.resolve(d, "Web Services API")["results"][0]["decision_status"], "CONFLICTED")

    def test_edition_status_is_separate_from_customer_status(self):
        inv = {"holdings": [{"offer_id": "offer-comms-growth", "verification": "SELF_REPORTED"}]}
        item = mod.resolve(DATA, "Industries CPQ", edition="Communications Cloud Advanced", inventory=inv)["results"][0]
        self.assertEqual(item["edition_status"], "INCLUDED_IN_EDITION_NOT_CUSTOMER_VERIFIED")
        self.assertEqual(item["decision_status"], "NOT_AVAILABLE_IN_HELD_EDITION_PER_PUBLIC_SOURCE")
        self.assertEqual(item["held_path_ids"], ["path-industries-cpq-growth-absent"])
        self.assertIsNone(mod.resolve(DATA, "Industries CPQ")["results"][0]["edition_status"])

    def test_contract_addon_outranks_self_reported_edition(self):
        inv = {"holdings": [{"offer_id": "offer-enterprise", "verification": "SELF_REPORTED"},
                            {"offer_id": "addon-web-services-api", "verification": "CONTRACT_VERIFIED", "evidence_ref": "private:test"}]}
        item = mod.resolve(DATA, "Web Services API", inventory=inv)["results"][0]
        self.assertEqual(item["decision_status"], "ADDON_PURCHASE_CONFIRMED_TECHNICAL_CHECK_REQUIRED")

    def test_exported_edges_keep_eligibility_conditions_and_section(self):
        edges = {e["id"]: e for e in mod.export_graph(DATA)["edges"]}
        for path in DATA["feature_entitlement_paths"]:
            edge = edges[path["id"]]
            self.assertEqual((edge["source_section"], edge["eligible_offer_ids"], edge["conditions"]),
                             (path["source_section"], path.get("eligible_offer_ids", []), path.get("conditions", [])))

    def test_absence_needs_verified_evidence_and_cannot_contradict_inclusion(self):
        d = copy.deepcopy(DATA)
        path = next(p for p in d["feature_entitlement_paths"] if p["id"] == "path-industries-cpq-growth-absent")
        path["verification"] = "UNVERIFIED"
        item = mod.resolve(d, "Industries CPQ", edition="Communications Cloud Growth")["results"][0]
        self.assertEqual(item["decision_status"], "NO_EVIDENCE_NOT_PROOF_OF_ABSENCE")
        path["offer_id"] = "offer-comms-advanced"
        with self.assertRaises(ValueError):
            mod.validate(d)

    def test_verified_path_needs_source_url(self):
        d = copy.deepcopy(DATA)
        d["sources"][0]["url"] = None
        with self.assertRaisesRegex(ValueError, "https URL"):
            mod.validate(d)

    def test_dangling_price_references_rejected(self):
        for ref in ("nowhere.yaml#x", "pricing-intelligence/data/seed-eu-2026-11-22.yaml#price-comms-growth", ""):
            d = copy.deepcopy(DATA)
            d["offers"][0]["billing"]["price_observation_ref"] = ref
            with self.assertRaisesRegex(ValueError, "price_observation_ref"):
                mod.validate(d)
        d = copy.deepcopy(DATA)
        d["price_conflicts"][0]["observations"][0]["source_ref"] = "source-missing"
        with self.assertRaisesRegex(ValueError, "source_ref"):
            mod.validate(d)

    def test_product_filter_points_to_matches_in_other_products(self):
        result = mod.resolve(DATA, "Web Services API", "sales")
        self.assertEqual((result["status"], result["results"]), ("MATCHES_ONLY_IN_OTHER_PRODUCTS", []))
        self.assertEqual([m["product"] for m in result["matches_in_other_products"]], ["ai-app-dev"])
        self.assertEqual(mod.resolve(DATA, "Web Services API")["matches_in_other_products"], [])

    def test_search_matches_word_starts_but_not_fragments(self):
        def ids(query):
            return [r["feature_id"] for r in mod.resolve(DATA, query)["results"]]
        self.assertEqual(ids("TMF"), ["feature-tmf-apis"])
        self.assertEqual(ids("tmf api"), ["feature-tmf-apis"])
        self.assertEqual(ids("feature-tmf-apis"), ["feature-tmf-apis"])
        self.assertEqual(set(ids("CPQ")), {"feature-revenue-cpq", "feature-industries-cpq"})
        for query in ("", "a", "ap", "loud", "(", "duct"):
            self.assertEqual(ids(query), [], query)

    def test_price_conflicts_are_returned_and_validated(self):
        paths = mod.resolve(DATA, "TMF APIs", edition="Communications Cloud Growth")["results"][0]["paths"]
        amounts = {(o["amount"], o["currency"]) for o in paths[0]["price_conflicts"][0]["observations"]}
        self.assertEqual(amounts, {("325", "EUR"), ("300", "EUR"), ("300", "USD")})
        d = copy.deepcopy(DATA)
        d["price_conflicts"][0]["observations"][0].pop("source_ref")
        with self.assertRaises(ValueError):
            mod.validate(d)

    def test_bss_suite_is_purchase_option_not_confirmation(self):
        item = mod.resolve(DATA, "B2B Enterprise Product Catalog", inventory={"holdings": []})["results"][0]
        self.assertEqual(item["decision_status"], "PURCHASE_OPTION_NOT_CONFIRMED")
        self.assertEqual(item["paths"][0]["relation"], "AVAILABLE_AS_ADDON")

    def test_unverified_path_cannot_become_purchase_confirmation(self):
        d = copy.deepcopy(DATA)
        next(p for p in d["feature_entitlement_paths"] if p["id"] == "path-b2b-catalog-bss-addon")["verification"] = "UNVERIFIED"
        item = mod.resolve(d, "B2B Enterprise Product Catalog")["results"][0]
        self.assertEqual(item["decision_status"], "NO_EVIDENCE_NOT_PROOF_OF_ABSENCE")
        self.assertEqual(item["paths"][0]["verification"], "UNVERIFIED")

    def test_unknown_feature_not_treated_as_unavailable(self):
        result = mod.resolve(DATA, "Nonexistent Licensed Something")
        self.assertEqual(result["status"], "NO_EVIDENCE_NOT_PROOF_OF_ABSENCE")
        self.assertEqual(result["results"], [])

    def test_verified_customer_holding_does_not_verify_technical_access(self):
        inv = {"holdings": [{"offer_id": "offer-comms-advanced", "verification": "CONTRACT_VERIFIED", "evidence_ref": "private:order-form-123"}]}
        item = mod.resolve(DATA, "TMF APIs", "communications", inventory=inv)["results"][0]
        self.assertEqual(item["decision_status"], "COMMERCIAL_PATH_INCLUDED_TECHNICAL_CHECK_REQUIRED")
        self.assertEqual(item["technical_license_status"], "UNKNOWN")

    def test_self_report_does_not_upgrade_to_contract_verified(self):
        inv = {"holdings": [{"offer_id": "offer-comms-advanced", "verification": "SELF_REPORTED"}]}
        item = mod.resolve(DATA, "TMF APIs", "communications", inventory=inv)["results"][0]
        self.assertEqual(item["decision_status"], "SELF_REPORTED_HOLDING_TECHNICAL_CHECK_REQUIRED")

    def test_false_contract_verified_is_rejected(self):
        with self.assertRaises(ValueError):
            mod.resolve(DATA, "TMF APIs", inventory={"holdings": [{"offer_id": "offer-comms-growth", "verification": "CONTRACT_VERIFIED"}]})

    def test_non_addon_cannot_be_available_as_addon(self):
        d = copy.deepcopy(DATA)
        d["feature_entitlement_paths"][0]["relation"] = "AVAILABLE_AS_ADDON"
        with self.assertRaises(ValueError):
            mod.validate(d)

    def test_fake_sku_rejected(self):
        d = copy.deepcopy(DATA)
        d["sku_records"].append({"id": "sku-invented", "offer_id": "offer-comms-growth", "actual_sku": "GUESS-001", "verification": "UNVERIFIED"})
        with self.assertRaises(ValueError):
            mod.validate(d)

    def test_unreferenced_source_rejected(self):
        d = copy.deepcopy(DATA)
        d["feature_entitlement_paths"][0]["source_id"] = "missing"
        with self.assertRaises(ValueError):
            mod.validate(d)

    def test_export_graph_counts(self):
        graph = mod.export_graph(DATA)
        self.assertEqual(graph["counts"], {"features": 5, "offers": 10, "edges": 11, "verified_orderable_skus": 0})


if __name__ == "__main__":
    unittest.main()
