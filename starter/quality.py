from lib.types import BatchAction, RuleResult, RuleSpec


def summarize_rule(rule: RuleSpec, eligible_count: int, bad_ids: list[str]) -> RuleResult:
    ids = sorted(set(bad_ids))
    if eligible_count < 0 or len(ids) > eligible_count:
        raise ValueError("Invalid eligible count")
    rate = (eligible_count - len(ids)) / eligible_count if eligible_count else None
    outcome = "NO_DATA"
    action = "WARN" if rule.severity == "WARN" else "HOLD"
    if eligible_count:
        outcome = "PASS" if (eligible_count - len(ids)) * 100 >= rule.threshold * eligible_count else "FAIL"
        action = "PASS" if outcome == "PASS" else rule.action
    return RuleResult(rule.rule_id, eligible_count, ids, rate, outcome, rule.severity, action)


def decide_action(results: list[RuleResult]) -> BatchAction:
    order = ["PASS", "WARN", "QUARANTINE", "HOLD"]
    return max((r.action for r in results), key=order.index, default="PASS")
