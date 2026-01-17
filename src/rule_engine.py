def evaluate_rules(text, text_rules, risk_config):
    score = risk_config.get("base_score", 100)
    deductions = risk_config.get("deductions", {})
    results = []

    text_lower = text.lower()

    for rule in text_rules:
        rule_id = rule.get("id", "UNKNOWN")
        severity = rule.get("severity", "low")

        violated = False
        flagged = False
        explanation = "No issues detected"

        # 1️⃣ Forbidden patterns (hard violation)
        for pattern in rule.get("forbidden_patterns", []):
            if pattern.lower() in text_lower:
                violated = True
                explanation = f"Forbidden expression detected: '{pattern}'"
                score -= deductions.get(f"{severity}_violation", 0)
                break

        # 2️⃣ Flag patterns (soft risk)
        if not violated:
            for pattern in rule.get("flag_patterns", []):
                if pattern.lower() in text_lower:
                    flagged = True
                    explanation = f"Expectation-boosting expression detected: '{pattern}'"
                    score -= deductions.get(f"{severity}_flag", 0)
                    break

        # 3️⃣ Required notice check
        if rule.get("required_if_any_text"):
            required_found = any(
                p.lower() in text_lower
                for p in rule.get("required_any_patterns", [])
            )
            if not required_found:
                violated = True
                explanation = "Required age / responsible gaming notice missing"
                score -= deductions.get("missing_required_notice", 0)

        # Status assignment
        if violated:
            status = "violated"
        elif flagged:
            status = "warning"
        else:
            status = "passed"

        results.append({
            "rule_id": rule_id,
            "status": status,
            "explanation": explanation,
            "severity": severity
        })

    score = max(risk_config.get("score_bounds", {}).get("min", 0), score)
    return score, results
