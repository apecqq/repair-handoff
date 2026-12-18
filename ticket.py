def decide(repaired, retest):
    """Return the next action for a fictional repair ticket."""
    if type(repaired) is not bool or retest not in ("pending", "pass", "fail"):
        return "INVALID"
    if not repaired:
        return "REPAIR"
    if retest == "pending":
        return "RETEST"
    return "CLOSE" if retest == "pass" else "REWORK"
