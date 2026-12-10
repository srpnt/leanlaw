"""Make the publication census filterable by the legal question its evidence answers."""

import argparse
from collections import Counter
import gzip
import json

from link_versions import DATA


def classify(r):
    f=set(r["findings"])
    role=set(r["roles"])
    if "court_annulled_whole_publication" in f:
        return "Publication annulled by Constitutional Court"
    if "court_commencement_barred_then_deleted_see_order" in f:
        return "Commencement barred and uncommenced statute deleted"
    if "court_interim_suspension_then_statutory_repeal_see_order" in f:
        return "Statutory repeal following interim suspension"
    if "in_force_repeal_scheduled_after_cutoff" in f:
        return "In force at cutoff; later repeal scheduled"
    if "statute_original_in_force_as_amended" in f:
        return "In force as amended"
    if f & {"constitution_original","separately_listed_constitution"}:
        return "Constitution"
    if f & {"constituent_amendment","referendum_result_court_record","founding_constitutional_decision",
            "founding_declaration","founding_minority_rights_charter","founding_severance_decision"}:
        return "Constitutional amendment or founding instrument"
    if f & {"expressly_repealed_original","amendment_to_expressly_repealed_law","historic_predecessor_amendments"}:
        return "Documented repeal or supersession"
    if f & {"constitutional_court_order","constitutional_court_decision","court_judgment_on_standing_orders",
            "parliamentary_standing_orders","standing_orders_amendment"}:
        return "Court record or parliamentary standing orders"
    if f & {"parliamentary_statutory_interpretation","statutory_publication_correction","official_consolidated_edition",
            "official_statute_consolidation","correction_of_consolidation","promulgation_document"}:
        return "Interpretation, correction or edition"
    if "outside_statute_form" in f or "outside_statute_scope" in f or "budget_outside_ordinary_statute_scope" in f:
        return "Other type of instrument"
    if f & {"future_under_commencement_clause","commencement_after_cutoff","general_commencement_after_cutoff",
            "commencement_condition_not_met","catalogue_future_commencement"}:
        return "Future or unfulfilled commencement"
    if f & {"excluded_repealed","historical_statute_repealed","historical_statute_expressly_repealed",
            "adopted_statute_repealed","excluded_expired","residual_cessation_documented",
            "successor_repeals_cited_edition","expressly_repealed","express_repeal_identified"}:
        return "Documented repeal or expiry"
    if any(v.startswith("budget_year_closed_") for v in f):
        return "Earlier budget; identified later or case-specific effects"
    if f & {"repealed_with_transitional_application","pending_cases_saved","pending_cases_transition",
            "historical_transition","review_residual_provisions","review_retained_provisions",
            "review_replacement_regulations","review_replacement_regulation","special_legislation_adopted",
            "historic_rule_application","historical_property_effect_attested","former_federal_law_historical_effect_attested",
            "payment_measure_confined_to_2015","repeal_with_saving"}:
        return "Transitional or historical application"
    if f & {"protection_continues_original_act_status_open","published_partial_cessation_clause",
            "partial_application_supported","catalogue_reports_limited_scope","conditional_partial_repeal_requires_review",
            "published_limited_power_ended","court_annulled_provisions","partial_or_qualified_repeal"}:
        return "Partial or conditional scope"
    if f & {"listed_current_commenced","catalogue_indicates_active","commenced_and_listed_in_government_snapshot",
            "adoption_act_catalogue_indicates_active"}:
        return "Listed current with commencement or adoption evidence"
    if "listed_current_date_unverified" in f:
        return "Listed current; verify commencement"
    if f & {"specific_adoption_item_removed","single_adoption_act_repealed","multi_adoption_act_repealed"}:
        return "Statutory adoption repealed or narrowed"
    if {"active_label_conflicts_with_cessation_date","own_commencement_clause"} <= f:
        return "Recorded cessation date is the amendment's commencement"
    if f & {"catalogue_active_with_qualified_cessation_note","active_label_conflicts_with_cessation_date"}:
        return "Status evidence needs reconciliation"
    if f & {"catalogue_lists_cessation_by_cutoff","catalogue_dated_cessation","child_catalogue_marks_inactive",
            "catalogue_inactive_with_cessation_date","catalogue_inactive_check_cessation_evidence",
            "review_qualified_or_missing_cessation"}:
        return "Catalogue cessation or inactive status"
    if f & {"independent_provision_requires_successor_review","amends_additional_instrument","successor_provision_identified"}:
        return "Separate provision in a change to an older statute"
    if f & {"commencement_confirmed","commencement_only","commencement_condition_satisfied"}:
        return "Commencement evidenced; continuing force open"
    if role & {"consolidation","official_consolidation","correction","gazette_pointer_to_supplement",
               "gazette_supplement_full_text","duplicate_promulgated_enactment"} or "consolidated_edition" in f:
        return "Edition, correction or publication pointer"
    if role & {"amendment_candidate","linked_change_document","repeal_instrument","amending_statute"}:
        return "Change publication; consult its own provisions"
    if "levy_period_ended_formal_status_requires_review" in f:
        return "Levy period ended; formal status open"
    if "historic_transition_amendment" in f or "constitutional_transition_requires_review" in role:
        return "Historical constitutional transition"
    if role == {"related_document"}:
        return "Related document"
    return "Individual status requires review"


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check",action="store_true")
    args=p.parse_args()
    with gzip.open(DATA/"publication-census.jsonl.gz","rt",encoding="utf-8") as f:
        rows=list(map(json.loads,f))
    lines=["cutoff_evidence_class\tseries\ttitle\tpublication_or_source\tsource_findings\troles\tcatalogue_ids\tadditional_evidence\trecord_key"]
    counts=Counter()
    for r in sorted(rows,key=lambda x:(classify(x),x["title"].casefold(),x["key"])):
        category=classify(r)
        counts[category]+=1
        fields=[category,r["series"],r["title"],r["url"],", ".join(r["findings"]),", ".join(r["roles"]),
                ", ".join(r["ids"])," | ".join(r["evidence"]),r["key"]]
        lines.append("\t".join(" ".join(field.split()) for field in fields))
    payload=("\n".join(lines)+"\n").encode("utf-8-sig")
    path=DATA/"status-at-cutoff.tsv"
    if args.check:
        if path.read_bytes()!=payload:
            raise ValueError("Cutoff status index differs")
    else:
        path.write_bytes(payload)
    print(dict(counts))


if __name__=="__main__":
    main()
