"""V1.0 preflight checklist; cannot enable live trading."""
REQUIRED=("data_license","point_in_time_data","independent_holdout","options_lifecycle","firm_rules_verified","external_paper_trial","reconciliation","security_review","incident_drill","human_approval")
def preflight(evidence):
    missing=[k for k in REQUIRED if not isinstance(evidence.get(k),str) or not evidence[k].strip()]
    return {"missing":missing,"status":"incomplete" if missing else "manual_review_required","live_enabled":False}
