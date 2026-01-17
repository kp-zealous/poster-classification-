import os
import time

def estimate_tokens(text: str) -> int:
    # Rough multilingual estimate
    return max(1, int(len(text) / 4))

def classify(score, rule_results, policy):
    labels = policy.get("labels", {})

    if any(r["status"] == "violated" and r.get("severity") == "high" for r in rule_results):
        return "notgoodposter"

    if score >= labels.get("goodposter", {}).get("score_min", 80):
        return "goodposter"

    if score <= labels.get("notgoodposter", {}).get("score_max", 60):
        return "notgoodposter"

    return "humancheck"


def build_analysis(
    image_path,
    extracted_text,
    layout_result,
    visual_result,
    rule_results,
    score,
    classification_policy,
    start_time
):
    filename = os.path.basename(image_path)
    elapsed = round(time.time() - start_time, 2)

    classification = classify(score, rule_results, classification_policy)

    tokens = estimate_tokens(extracted_text)

    # ---------- ENGLISH ----------
    analysis_en = {
        "summary": "Automated compliance analysis of a pachinko advertisement poster under Japanese industry guidelines.",
        "details": (
            f"Poster file: {image_path}\n\n"
            f"[Text Analysis]\n{extracted_text}\n\n"
            f"[Layout Analysis]\n{layout_result}\n\n"
            f"[Visual Analysis]\n{visual_result}\n\n"
            f"[Rule Evaluation]\n"
            + "\n".join(
                f"- {r['rule_id']} ({r['status']}): {r['explanation']}"
                for r in rule_results
            )
        ),
        "rule_results": rule_results,
        "final_comment": (
            f"Final compliance score: {score}. "
            f"Classification result: {classification}."
        )
    }

    # ---------- JAPANESE ----------
    analysis_ja = {
        "summary": "日本のパチンコ広告ガイドラインに基づく自動コンプライアンス分析結果です。",
        "details": (
            f"対象ファイル: {image_path}\n\n"
            f"【テキスト分析】\n{extracted_text}\n\n"
            f"【レイアウト分析】\n{layout_result}\n\n"
            f"【ビジュアル分析】\n{visual_result}\n\n"
            f"【ルール判定】\n"
            + "\n".join(
                f"- {r['rule_id']}（{r['status']}）: {r['explanation']}"
                for r in rule_results
            )
        ),
        "rule_results": rule_results,
        "final_comment": (
            f"最終コンプライアンススコア: {score}。"
            f"判定結果: {classification}。"
        )
    }

    return {
        "filename": image_path,
        "classification": classification,
        "score": score,
        "analysis_en": analysis_en,
        "analysis_ja": analysis_ja,
        "estimated_tokens": tokens,
        "estimated_time_sec": elapsed
    }
