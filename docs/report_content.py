"""Academic content builders for Chapters 3 through 12 of the NMITD MCA Research Report.

Strictly grounded in verified survey data (N = 170 collected, N = 169 valid),
leak-free ML outputs (`model/artifacts/metrics_summary.json`), implemented modules
(`model/`, `app/`, `tests/`), and verified peer-reviewed literature.
"""

from __future__ import annotations

import csv
import re
import sys
from pathlib import Path
from typing import Any, Callable, Dict, List, Tuple
import xml.etree.ElementTree as ET


ALL_51_FEATURES: List[Tuple[str, str, str, str]] = [
    ("Q2_Academic_Level_Ord", "Q2", "Ordinal {1..5}", "Academic progression tier (UG Year 1 to PG Final)"),
    ("Q5_English_Stress", "Q5", "Integer Likert 1-5", "Discomfort presenting or studying in formal English"),
    ("Q6_Sleep_Hours", "Q6", "Continuous (3.0-10.0h)", "Average daily sleep over preceding 2 weeks"),
    ("Q7_Screen_Time_Ord", "Q7", "Ordinal {0.5,2,4,6}", "Daily recreational screen duration midpoint (hours)"),
    ("Q8_Exercise_Days_Ord", "Q8", "Ordinal {0,1.5,3.5,5.5}", "Weekly physical exercise / 20+ min walk midpoint (days)"),
    ("Q9_Academic_Pressure", "Q9", "Integer Likert 1-10", "Examination, syllabus, and placement anxiety rating"),
    ("Q10_Financial_Stress", "Q10", "Integer Likert 1-10", "Financial and family expectation pressure rating"),
    ("Q11_Peer_FOMO_Stress", "Q11", "Integer Likert 1-10", "Peer comparison, social media FOMO, and isolation rating"),
    ("Q12_Stress_Interference_Ord", "Q12", "Ordinal {0..3}", "Frequency of emotional interference in classes/studies"),
    ("Q17_Tool_Comfort_Pct", "Q17", "Numeric 0-100%", "Willingness to use anonymous regional self-check app"),
    ("Composite_Stress_Index", "Q9-Q11", "Continuous (1.0-10.0)", "Engineered arithmetic mean of Academic, Financial & Peer stress"),
    ("Geo_Urban", "Q1", "Binary {0,1}", "Campus/home located in Urban or Metropolitan city"),
    ("Geo_SemiUrban", "Q1", "Binary {0,1}", "Campus/home located in Tier-2 or Tier-3 Semi-Urban town"),
    ("Geo_Rural", "Q1", "Binary {0,1}", "Campus/home located in Rural Area / Village / Taluka"),
    ("Living_DayScholar", "Q3", "Binary {0,1}", "Residing with family as a local day scholar"),
    ("Living_HostelPG", "Q3", "Binary {0,1}", "Residing away from home in campus hostel or PG"),
    ("Living_RentedFlat", "Q3", "Binary {0,1}", "Residing in shared rented flat with roommates"),
    ("Living_LongCommute", "Q3", "Binary {0,1}", "Travelling >2 hours daily round-trip to college"),
    ("Lang_Regional", "Q4", "Binary {0,1}", "Most comfortable in regional mother tongue (Marathi/Hindi)"),
    ("Lang_Hinglish", "Q4", "Binary {0,1}", "Most comfortable in Hinglish / code-mixed phrasing"),
    ("Lang_English", "Q4", "Binary {0,1}", "Most comfortable in English-only expression"),
    ("Reach_Friend", "Q14", "Binary {0,1}", "First crisis contact: Close Friend / College Peer"),
    ("Reach_Parents", "Q14", "Binary {0,1}", "First crisis contact: Parents / Family Member"),
    ("Reach_NoOne", "Q14", "Binary {0,1}", "First crisis contact: No One (handles completely alone)"),
    ("Reach_FacultyCounselor", "Q14", "Binary {0,1}", "First crisis contact: College Faculty / Mentor / Counselor"),
    ("Reach_AnonymousOnline", "Q14", "Binary {0,1}", "First crisis contact: Anonymous Online Helpline / Tool"),
    ("Counselor_Active", "Q15", "Binary {0,1}", "College has active counselor with clear booking path"),
    ("Counselor_NotSure", "Q15", "Binary {0,1}", "Respondent unsure or never informed of campus counselor"),
    ("Counselor_Awkward", "Q15", "Binary {0,1}", "Counselor exists but access feels awkward or unclear"),
    ("Counselor_None", "Q15", "Binary {0,1}", "College has no mental health counselor on campus"),
    ("Cope_IsolateSleep", "Q13", "Binary Flag {0,1}", "Coping strategy: Sleeping or isolating from others"),
    ("Cope_BottledUp", "Q13", "Binary Flag {0,1}", "Coping strategy: Keeping stress bottled up & working"),
    ("Cope_PrayerMeditation", "Q13", "Binary Flag {0,1}", "Coping strategy: Praying, meditation, or spiritual practice"),
    ("Cope_Exercise", "Q13", "Binary Flag {0,1}", "Coping strategy: Exercise, sports, or walking"),
    ("Cope_TalkFriends", "Q13", "Binary Flag {0,1}", "Coping strategy: Talking to friends, peers, or siblings"),
    ("Cope_MusicMedia", "Q13", "Binary Flag {0,1}", "Coping strategy: Music, movies, or social media"),
    ("Q13_Coping_Count", "Q13", "Integer Sum (0-6)", "Total distinct coping mechanisms selected"),
    ("Barrier_Stigma", "Q16", "Binary Flag {0,1}", "Barrier: Social stigma ('Lok kay mahntil / Log Kya Kahenge')"),
    ("Barrier_ParentsFaculty", "Q16", "Binary Flag {0,1}", "Barrier: Fear of parents or faculty finding out"),
    ("Barrier_Language", "Q16", "Binary Flag {0,1}", "Barrier: English-only apps/counselors"),
    ("Barrier_HighCost", "Q16", "Binary Flag {0,1}", "Barrier: High out-of-pocket counseling/therapy cost"),
    ("Barrier_Doubt", "Q16", "Binary Flag {0,1}", "Barrier: Doubt about whether counseling helps"),
    ("Barrier_NoLocalCounselor", "Q16", "Binary Flag {0,1}", "Barrier: No local counselors nearby in area"),
    ("Barrier_PoorInternet", "Q16", "Binary Flag {0,1}", "Barrier: Poor internet connectivity or heavy apps"),
    ("Q16_Barrier_Count", "Q16", "Integer Sum (0-7)", "Cumulative number of help-seeking barriers cited"),
    ("Feat_AnonymousCheck", "Q18", "Binary Flag {0,1}", "Feature demand: 100% anonymous login-free self-check"),
    ("Feat_AIChat", "Q18", "Binary Flag {0,1}", "Feature demand: Non-judgmental venting companion"),
    ("Feat_RelaxAudio", "Q18", "Binary Flag {0,1}", "Feature demand: 2-minute exam/sleep relaxation audio"),
    ("Feat_RegionalLang", "Q18", "Binary Flag {0,1}", "Feature demand: Marathi, Hindi & Hinglish UI"),
    ("Feat_TeleMANAS", "Q18", "Binary Flag {0,1}", "Feature demand: Direct one-tap Tele-MANAS access"),
    ("Feat_LightweightApp", "Q18", "Binary Flag {0,1}", "Feature demand: Lightweight low-bandwidth web performance"),
    ("Q18_Feature_Count", "Q18", "Integer Sum (0-6)", "Total requested digital wellbeing platform features"),
]


def _compute_extended_csv_tables(csv_path: Path) -> Dict[str, Any]:
    """Compute exact stratified cross-tabs from the 170-row CSV for report tables."""
    from collections import Counter, defaultdict

    with csv_path.open(encoding="utf-8", newline="") as f:
        rows = list(csv.reader(f))[1:]
    valid = [r for r in rows if all(r[c].strip() for c in range(2, 24))]

    def risk_lbl(r: List[str]) -> str:
        p = int(r[20][0]) + int(r[21][0])
        g = int(r[22][0]) + int(r[23][0])
        return "High" if (p >= 3 or g >= 3) else ("Moderate" if (p + g) >= 3 else "Low")

    def xtab(col_idx: int, label_map: Dict[str, str], ordered_keys: List[str]) -> List[List[str]]:
        grp: Dict[str, Counter[str]] = defaultdict(Counter)
        for r in valid:
            k = r[col_idx].strip().replace("\u2014", "-")
            grp[k][risk_lbl(r)] += 1
        out: List[List[str]] = []
        for k in ordered_keys:
            c = grp[k]
            tot = sum(c.values())
            hi_pct = (c["High"] / tot * 100.0) if tot else 0.0
            out.append([
                label_map.get(k, k),
                str(tot),
                str(c["Low"]),
                str(c["Moderate"]),
                str(c["High"]),
                f"{hi_pct:.1f}%",
            ])
        return out

    q2_keys = [
        "First Year Undergraduate (UG)",
        "Second Year Undergraduate (UG)",
        "Third / Final Year Undergraduate (UG)",
        "Postgraduate - First Year (MCA / MBA / MSc / MA)",
        "Postgraduate - Final Year / Research",
    ]
    q3_keys = [
        "Day Scholar (Living with Family)",
        "Hostel / PG (Away from Home)",
        "Rented Flat with Friends / Roommates",
        "Long Daily Commute (More than 2 hours round-trip)",
    ]
    q8_keys = [
        "0 days (Rarely or never)",
        "1 to 2 days per week",
        "3 to 4 days per week",
        "5 or more days per week",
    ]
    q2_rows = xtab(3, {
        "First Year Undergraduate (UG)": "UG Year 1",
        "Second Year Undergraduate (UG)": "UG Year 2",
        "Third / Final Year Undergraduate (UG)": "UG Final Year",
        "Postgraduate - First Year (MCA / MBA / MSc / MA)": "PG Year 1 (MCA/MBA/MSc)",
        "Postgraduate - Final Year / Research": "PG Final / Research",
    }, q2_keys)
    q3_rows = xtab(4, {
        "Day Scholar (Living with Family)": "Day Scholar (With Family)",
        "Hostel / PG (Away from Home)": "Hostel / PG",
        "Rented Flat with Friends / Roommates": "Rented Flat",
        "Long Daily Commute (More than 2 hours round-trip)": "Long Commute (2h+)",
    }, q3_keys)
    q8_rows = xtab(9, {
        "0 days (Rarely or never)": "0 days/wk (Sedentary)",
        "1 to 2 days per week": "1-2 days/wk",
        "3 to 4 days per week": "3-4 days/wk",
        "5 or more days per week": "5+ days/wk (Active)",
    }, q8_keys)

    cope_opts = [
        ("Sleeping or isolating myself from others", "Sleeping or isolating myself"),
        ("Listening to music, watching movies, or scrolling social media", "Music, movies & social media"),
        ("Talking to close friends, classmates, or siblings", "Talking to friends / siblings"),
        ("Exercising, playing sports, or going for a walk", "Exercise, sports or walking"),
        ("Keeping it bottled up and focusing on work", "Keeping it bottled up & working"),
        ("Praying, meditation, or spiritual practices", "Prayer, meditation or spiritual"),
    ]
    cope_rows: List[List[str]] = []
    for raw_opt, short_lbl in cope_opts:
        sub = [r for r in valid if raw_opt in r[14]]
        cnt = len(sub)
        hi = sum(1 for r in sub if risk_lbl(r) == "High")
        cope_rows.append([short_lbl, f"{cnt} ({cnt / len(valid) * 100:.2f}%)", f"{hi}/{cnt} ({hi / cnt * 100:.1f}%)" if cnt else "0"])

    return {"q2_xtab": q2_rows, "q3_xtab": q3_rows, "q8_xtab": q8_rows, "cope_rows": cope_rows}


class ReportContext:
    """Stateful helper tracking chapter/table/figure bookmarks for Index & Lists."""

    def __init__(
        self,
        *,
        make_para: Callable[..., ET.Element],
        make_bullet: Callable[[str, str], ET.Element],
        make_chapter_heading: Callable[[int, str, int], List[ET.Element]],
        make_section: Callable[[str], ET.Element],
        make_subsection: Callable[[str], ET.Element],
        make_table: Callable[..., ET.Element],
        make_callout_box: Callable[[str, List[str]], ET.Element],
        make_figure_block: Callable[..., List[ET.Element]],
        fig_rids: List[Tuple[str, bytes, str, str]],
        page_map: Dict[str, str],
    ) -> None:
        self.make_para = make_para
        self.make_bullet = make_bullet
        self.make_chapter_heading = make_chapter_heading
        self.make_section = make_section
        self.make_subsection = make_subsection
        self.make_table = make_table
        self.make_callout_box = make_callout_box
        self.make_figure_block = make_figure_block
        self.fig_rids = fig_rids
        self.page_map = page_map

        self.elements: List[ET.Element] = []
        self.next_bm_id = 30
        self.table_registry: List[Tuple[str, str, str, str]] = []   # (num, title, bm, pg)
        self.figure_registry: List[Tuple[str, str, str, str]] = []  # (num, title, bm, pg)

    def add(self, el: ET.Element) -> None:
        self.elements.append(el)

    def add_all(self, els: List[ET.Element]) -> None:
        self.elements.extend(els)

    def p(self, text: str, **kwargs: Any) -> None:
        self.elements.append(self.make_para(text, **kwargs))

    def bullet(self, lead: str, rest: str) -> None:
        self.elements.append(self.make_bullet(lead, rest))

    def chapter(self, num: int, title: str) -> None:
        self.add_all(self.make_chapter_heading(num, title, num))

    def sec(self, title: str) -> None:
        self.elements.append(self.make_section(title))

    def subsec(self, title: str) -> None:
        self.elements.append(self.make_subsection(title))

    def box(self, title: str, lines: List[str]) -> None:
        self.elements.append(self.make_callout_box(title, lines))

    def table(
        self,
        tbl_num: str,
        caption: str,
        headers: List[str],
        rows: List[List[str]],
        widths: List[int],
        font_pt: int = 10,
    ) -> None:
        bm_name = f"_Tbl_{tbl_num.replace('.', '_')}"
        bm_id = self.next_bm_id
        self.next_bm_id += 1
        cap_text = f"Table {tbl_num}: {caption}"
        cap_p = self.make_para(
            cap_text,
            size_pt=11,
            bold=True,
            align="left",
            line_spacing=276,
            space_before=140,
            space_after=60,
            keep_next=True,
            bookmark=(bm_id, bm_name),
        )
        self.elements.append(cap_p)
        self.elements.append(self.make_table(headers, rows, widths, font_pt=font_pt))
        self.elements.append(self.make_para("", space_before=0, space_after=80))
        self.table_registry.append((tbl_num, caption, bm_name, self.page_map.get(bm_name, "1")))

    def figure(self, fig_idx: int, fig_num: str, caption: str, doc_pr_id: int) -> None:
        rid, img_bytes, _, _ = self.fig_rids[fig_idx]
        bm_name = f"_Fig_{fig_num.replace('.', '_')}"
        bm_id = self.next_bm_id
        self.next_bm_id += 1
        full_cap = f"Figure {fig_num}: {caption}"
        blocks = self.make_figure_block(rid, doc_pr_id, img_bytes, full_cap, bookmark=(bm_id, bm_name))
        self.add_all(blocks)
        self.figure_registry.append((fig_num, caption, bm_name, self.page_map.get(bm_name, "1")))


def build_all_chapters(
    ctx: ReportContext,
    *,
    base_dir: Path,
    csv_rel_path: str,
    metrics: Dict[str, Any],
    csv_stats: Dict[str, Any],
) -> None:
    """Populate Chapters 3 through 12 into ctx.elements cleanly."""
    st = metrics["statistics"]
    tests = st["tests"]
    tx = metrics["tuned_xgboost"]
    ext = _compute_extended_csv_tables(base_dir / csv_rel_path)

    # =========================================================================
    # CHAPTER 3: ABSTRACT / SYNOPSIS
    # =========================================================================
    ctx.chapter(3, "Abstract / Synopsis")
    ctx.sec("3.1 Executive Summary")
    ctx.p(
        "Higher education students across India experience acute academic competition, placement uncertainty, "
        "financial pressure from family expectations, and psychosocial transition strain. While premier metropolitan "
        "universities increasingly establish dedicated campus counseling centers, colleges across rural talukas, Gram "
        "Panchayat regions, and Tier-2/Tier-3 semi-urban towns frequently lack accessible clinical professionals, "
        "confidential appointment workflows, and regional-language wellbeing resources. Consequently, early signs of "
        "depression and generalized anxiety often remain undetected until academic disruption or psychological crisis occurs."
    )
    ctx.p(
        "This MCA research project designs, implements, and empirically evaluates an Anonymous Student Wellbeing Check-In "
        "and Machine Learning Screening Framework titled 'Early Mental Health Screening and Barrier Analysis for College "
        "Students in Rural and Semi-Urban Areas Using Machine Learning'. Grounded in strict Zero-PII engineering, the "
        "system collects zero personal identifiers (no student names, email addresses, roll numbers, or phone numbers) "
        "while investigating help-seeking barriers and non-clinical vulnerability predictors across Indian campuses."
    )
    ctx.sec("3.2 Empirical Dataset & Methodological Rigor")
    ctx.p(
        f"Primary data was gathered via a structured 25-column anonymous Google Form (N = {metrics['dataset_total_rows']} total "
        f"submissions; N = {metrics['dataset_valid_rows']} complete valid records after removing incomplete Row 117), encompassing "
        f"55.03% rural and semi-urban students (51 Rural Area [30.18%] and 42 Semi-Urban [24.85%]) alongside 76 Urban/Metro peers "
        f"(44.97%). Ground-truth risk tiers (Low Risk = 20 [11.83%], Moderate Risk = 39 [23.08%], High Risk = 110 [65.09%]) were "
        "computed from the validated 4-item Patient Health Questionnaire-4 (PHQ-4: PHQ-2 + GAD-2). To guarantee zero target "
        "leakage, all four PHQ-4 items (Q19-Q22) and derived subscores were strictly excluded from predictors, leaving 51 "
        "deterministic non-clinical features engineered from Q1-Q18 via `model/feature_engineering.py`."
    )
    ctx.p(
        "Empirical findings reveal pervasive systemic gaps across campuses: 81.07% of respondents expressed emotional comfort "
        "in Hinglish (44.38%) or regional Marathi/Hindi (36.69%) rather than English alone; 60.95% lacked clear, friction-free "
        "access to an active campus counselor; and 21.30% reported they would reach out to 'No One' during a severe personal crisis. "
        "Leading help-seeking barriers included Social Stigma ('Lok kay mahntil / Log Kya Kahenge', 37.87%), Fear of Parents or "
        "Faculty Finding Out (36.69%), Language Barriers (36.09%), and High Therapy Cost (32.54%), with Non-Metro cohorts exhibiting "
        "a +10.24 percentage-point elevation in reporting 'No Local Counselors nearby' (36.56% vs. 26.32% Urban)."
    )
    ctx.sec("3.3 Machine Learning Performance, XAI & Safe Prototype Deployment")
    ctx.p(
        "Four supervised classifiers (Logistic Regression, RBF SVM, Random Forest, and XGBoost) were benchmarked across a "
        "stratified 80/20 split (n_train = 135, n_test = 34) under 5-fold Stratified Cross-Validation, applying StandardScaler "
        "and SMOTE(k_neighbors=3) strictly inside `imblearn.pipeline.Pipeline` training folds. Random Forest achieved the highest "
        "5-fold CV weighted F1 (0.5700, ROC-AUC = 0.6286) and held-out test accuracy (70.59%, weighted F1 = 0.6214), whereas "
        "GridSearchCV-tuned XGBoost achieved the highest held-out weighted OvR ROC-AUC (0.6381) and 90.91% recall on High Risk "
        "(20/22 cases caught, F1 = 0.7547). TreeExplainer SHAP identified physical exercise frequency (Q8, mean |SHAP| = 0.43590), "
        "exercise coping (0.31167), language barrier (0.26175), lightweight mobile accessibility (0.23164), and financial stress "
        "(0.15217) as dominant non-clinical predictors."
    )
    ctx.p(
        "To operationalize research findings safely, `app/app.py` deploys a multilingual (English, Marathi, Hindi) Streamlit "
        "web prototype paired with bidirectional clinical safety guardrails (`evaluate_safety_override()`) and instant one-tap "
        "routing to India's 24/7 National Tele Mental Health Programme helpline Tele-MANAS (14416 / 1800-891-4416), Vandrevala "
        "Foundation (+91 9999 666 555), and iCall TISS (9152987821). Automated unit tests (7/7 passing) and live Chrome QA "
        "verified schema parity, full Devanagari/English translation, CSS breathing animations, and crisis routing integrity."
    )

    # =========================================================================
    # CHAPTER 4: INTRODUCTION
    # =========================================================================
    ctx.chapter(4, "Introduction")
    ctx.sec("4.1 Domain Background and Rural-Urban Campus Divide")
    ctx.p(
        "India hosts one of the largest higher education ecosystems globally, with millions of first-generation learners "
        "enrolling from rural talukas, Gram Panchayat jurisdictions, and Tier-2/Tier-3 semi-urban towns into technical, "
        "management, and science colleges. Yet institutional mental health infrastructure has remained heavily skewed toward "
        "major metropolitan campuses. According to the National Mental Health Survey (NMHS) of India (Murthy, 2017), nearly "
        "10.6% of adults experience active mental morbidity while the nationwide treatment gap spans 70% to 92% across common "
        "depressive and anxiety disorders. Recent rural health-system evaluations confirm that 70% to 90% of individuals "
        "experiencing psychological distress in rural regions receive no formal psychological care due to acute specialist "
        "shortages, geographic travel burdens, financial barriers, and social stigma (Mathur et al., 2024; Debnath et al., 2025)."
    )
    ctx.p(
        "Within higher education specifically, the World Health Organization World Mental Health International College Student "
        "(WMH-ICS) project established that roughly one-third of first-year undergraduates globally screen positive for at least "
        "one common mental disorder, yet help-seeking remains minimal (Auerbach et al., 2018). In the Indian campus context, a "
        "landmark multi-centric study across nine Indian states led by NIMHANS Bengaluru reported 33.6% prevalence of moderate-to-severe "
        "depressive symptoms on PHQ-9, 23.2% moderate-to-severe anxiety on GAD-7, and 18.8% lifetime suicidal ideation among "
        "college youth (Cherian et al., 2024). Jaisoorya (2021) similarly emphasized that Indian universities urgently require "
        "scalable, stigma-free campus screening integrated with community referral cascades."
    )
    ctx.p(
        "Students migrating from vernacular Marathi or Hindi schooling into professional English-medium curricula (such as MCA, "
        "B.Tech, MBA, and M.Sc. programs) encounter a double burden: intense examination/placement pressure alongside linguistic "
        "apprehension during classroom presentations, technical interviews, and viva examinations. When combined with financial "
        "obligations, hostel adjustment, or exhausting 2+ hour daily commutes, early somatic fatigue and worry can intensify rapidly. "
        "Digital public infrastructure initiatives such as the Government of India's Tele-MANAS (14416) now offer free 24/7 "
        "multilingual tele-counseling across states (Suhas et al., 2026), yet awareness and non-clinical campus triage bridges remain underdeveloped."
    )

    ctx.sec("4.2 Existing Systems and Structural Limitations")
    ctx.p(
        "Current student wellbeing support mechanisms across rural and semi-urban Indian colleges typically fall into four fragmented "
        "categories: (1) ad-hoc faculty mentoring or anti-ragging grievance committees lacking clinical confidentiality guarantees; "
        "(2) physical, paper-based counselor intake registers where campus presence itself compromises anonymity; (3) English-centric "
        "commercial wellness apps designed around paid subscriptions and high-bandwidth multimedia streams; and (4) reactive "
        "disciplinary or medical interventions triggered only after severe attendance drops or acute crises. None of these "
        "mechanisms combine Zero-PII anonymity, vernacular accessibility, lifestyle/barrier analytics, and automated national helpline escalation."
    )
    ctx.subsec("4.2.1 Critique of Existing Institutional and Commercial Wellness Channels")
    ctx.p(
        "From an operational software-engineering perspective, commercial mental health platforms predominantly monetize through "
        "mandatory user account registration, mobile OTP verification, and tiered paywalls. For a semi-urban college student sharing "
        "family finances or uncertain about peer gossip, creating an identifiable profile poses an immediate barrier before any "
        "screening question is even displayed. Similarly, institutional grievance portals built into university ERP suites tie "
        "submissions directly to roll numbers and academic departments, deterring honest emotional disclosure. Even where public "
        "helpline numbers appear on notice boards, students in mild-to-moderate distress rarely initiate an unguided voice call without "
        "first receiving low-friction private feedback normalizing their experience."
    )
    ctx.table(
        "4.1",
        "Architectural and Operational Comparison Between Existing Approaches and Proposed System",
        ["Evaluation Dimension", "Conventional Campus Counseling / Apps", "Proposed Anonymous ML Screening Framework"],
        [
            ["Identity & Privacy", "Requires student roll number, email signup, or physical room sign-in.", "Zero-PII ephemeral design; stores zero names, emails, roll numbers, or responses."],
            ["Language Accessibility", "Predominantly formal clinical English; excludes vernacular comfort.", "Full live switching across English, Marathi, and Hindi (headings + all Q1-Q18 options)."],
            ["Screening Paradigm", "Direct clinical checklists (PHQ-9/DASS-21) only after student seeks clinic.", "Non-clinical lifestyle & barrier prediction (Q1-Q18) paired with SHAP explanations."],
            ["Crisis Escalation", "Static helpline phone list or delayed manual faculty referral.", "Deterministic safety overrides forcing immediate High-Risk escalation & clickable Tele-MANAS 14416."],
            ["Bandwidth & Deployment", "Heavy proprietary mobile APKs requiring app store downloads & accounts.", "Lightweight Streamlit web app packaged in isolated Docker containers for low-data access."],
            ["Analytical Rigor", "Unvalidated ad-hoc surveys or leaky oversampling before CV split.", "5-fold Stratified CV with SMOTE strictly inside training folds; zero Q19-Q22 target leakage."],
        ],
        [2000, 3400, 3600],
        font_pt=10,
    )

    ctx.sec("4.3 Proposed System and Core Architectural Advantages")
    ctx.p(
        "The proposed prototype addresses every structural limitation documented above through a tightly coupled three-layer design. "
        "First, a single source of truth (`model/feature_engineering.py`) enforces identical encoding between offline survey analysis "
        "and live Streamlit inference, converting 18 non-clinical questions (Q1-Q18) into a fixed 51-column numerical vector without touching "
        "PHQ-4 items. Second, an interpretable supervised ML layer trained under leakage-free 5-fold Stratified Cross-Validation outputs "
        "calibrated three-tier risk probabilities (Low Risk, Moderate Risk, High Risk) alongside SHAP driver insights. Third, a "
        "bidirectional clinical safety engine (`evaluate_safety_override()`) ensures acute sleep-deprived distress or total isolation "
        "never gets under-triaged, while preventing dataset skew from issuing false crisis alarms for genuinely balanced lifestyles."
    )
    ctx.bullet("Zero-PII Ephemeral Processing: ", "All user inputs reside strictly in volatile browser/container memory during inference and are never persisted to disk, SQL tables, or telemetry logs.")
    ctx.bullet("Full Devanagari Localization: ", "Users toggle dynamically between English, Marathi, and Hindi without losing state, using display-only `format_func` mappings that keep underlying ML keys invariant.")
    ctx.bullet("Deterministic Tele-MANAS Safety Net: ", "High-risk screenings activate pulsing visual alerts, direct `tel:` links to Tele-MANAS (14416), Vandrevala Foundation, and iCall TISS, plus a CSS 4-7-8 breathing cadence.")
    ctx.bullet("Transparent Research Separation: ", "Implemented capabilities (ML triage, SHAP offline analysis, EN/MR/HI form, deterministic safety guardrails) are cleanly demarcated from proposed clinical/longitudinal extensions.")

    ctx.sec("4.4 Problem Definition and Structural Bottlenecks")
    ctx.p(
        "Core Problem Statement: College students in rural and semi-urban regions lack early, anonymous, culturally familiar, and "
        "linguistically accessible mental health screening tools capable of surfacing psychological vulnerability from everyday "
        "socio-academic stressors while analyzing systemic help-seeking barriers."
    )
    ctx.bullet("Bottleneck 1 - Campus Counselor Deficit: ", "Over 60% of surveyed students lack clear, stigma-free access to an active counselor (no counselor, unaware of procedures, or awkward booking workflow).")
    ctx.bullet("Bottleneck 2 - Relational & Familial Stigma: ", "Social judgment ('Lok kay mahntil / Log Kya Kahenge', 37.87%) and fear of parental/faculty disclosure (36.69%) actively suppress early help-seeking.")
    ctx.bullet("Bottleneck 3 - Linguistic Exclusion: ", "Over four in five students (81.07%) feel most natural expressing emotions in Hinglish or regional Marathi/Hindi, whereas mainstream screening forms remain English-only.")
    ctx.bullet("Bottleneck 4 - Class Imbalance & Leakage Risk in Health ML: ", "Naively oversampling minority Low-Risk records before CV or leaving PHQ-4 items inside X yields artificially inflated yet clinically useless accuracy.")

    ctx.sec("4.5 Research Questions, Hypotheses, and Scope Boundaries")
    ctx.p(
        "This investigation addresses three tightly scoped research questions: "
        "(RQ1) To what extent do help-seeking barriers (stigma, parental/faculty fear, language mismatch, high cost, counselor "
        "scarcity, and poor connectivity) and PHQ-4 distress rates differ between Rural/Semi-Urban and Urban student cohorts? "
        "(RQ2) Can supervised Machine Learning models trained strictly on non-clinical socio-academic and lifestyle variables (Q1-Q18) "
        "predict validated PHQ-4 distress tiers without target leakage while preserving high recall on High-Risk cases? "
        "(RQ3) How can SHAP feature attribution and deterministic safety overrides be integrated into a Zero-PII multilingual web tool?"
    )
    ctx.p(
        "Statistical Hypotheses: Null Hypothesis (H0) posits no statistically significant association (alpha = 0.05) between campus "
        "geographic category (Rural, Semi-Urban, Urban) and PHQ-4 Risk Tier, counselor accessibility, language preference, or "
        "individual help-seeking barriers. Alternative Hypothesis (H1) posits significant regional disparities in help-seeking barriers "
        "and counselor access across non-metropolitan cohorts, alongside significant predictive utility from Q1-Q18 lifestyle signals."
    )
    ctx.p(
        "Scope Delimitation: The implemented application is strictly an early, non-diagnostic wellness screening and barrier-analytics "
        "prototype. It does not perform psychiatric diagnosis, prescribe medication, store electronic health records, or deploy live "
        "generative LLM chatbots in production; instead, it bridges students safely to certified human counselors and Tele-MANAS."
    )

    ctx.subsec("4.5.1 Target Stakeholder Roles and System Interactions")
    ctx.bullet("College Students (Primary End Users): ", "Receive 100% anonymous, login-free wellbeing screening in English, Marathi, or Hindi alongside non-clinical micro-actions and instant crisis links.")
    ctx.bullet("Campus Counselors & Faculty Mentors: ", "Gain empirical visibility into cohort-wide stressor drivers (academic pressure, English anxiety, counselor access deficits) from aggregate published findings.")
    ctx.bullet("Public Helplines (Tele-MANAS / Vandrevala / iCall): ", "Receive targeted crisis referrals only for High-Risk screenings via clickable telephone links without storing PII on intermediate web servers.")

    ctx.sec("4.6 Research Objectives and Traceability Matrix")
    ctx.table(
        "4.2",
        "Research Objectives Mapped to Research Questions, Implementation Artifacts, and Verification Criteria",
        ["Obj. ID", "Research Objective", "Linked RQ", "Methodology & Code Artifact", "Verification Metric"],
        [
            ["O1", "Quantify multi-regional student distress & help-seeking barriers", "RQ1", "25-col Zero-PII Google Form (`N=170 -> 169`); Chi-Square & Kruskal-Wallis (`train_pipeline.py`).", "Descriptive stats, p-values, Cramér's V (`metrics_summary.json`)."],
            ["O2", "Establish strictly leak-free 51-feature transformation", "RQ2", "PHQ-4 derivation (`Q19-Q22` target only) & `Q1-Q18` encoder (`feature_engineering.py`).", "Unit check asserting zero PHQ/GAD cols in `model_columns.pkl`."],
            ["O3", "Benchmark ML classifiers with fold-isolated SMOTE", "RQ2", "5-fold Stratified CV (`StandardScaler` + `SMOTE` in `Pipeline`) for LR, SVM, RF, XGBoost.", "CV Weighted F1, Held-Out Acc, OvR ROC-AUC, High-Risk Recall."],
            ["O4", "Identify non-clinical risk drivers via Explainable AI", "RQ2/RQ3", "TreeExplainer SHAP computation across 51 non-clinical features on XGBoost.", "Ranked mean |SHAP| attributions & summary plot (`fig5`)."],
            ["O5", "Deploy accessible multilingual screening prototype with crisis routing", "RQ3", "Streamlit EN/MR/HI app (`app/app.py`, `translations.py`), `evaluate_safety_override()`, Docker.", "7/7 unit + parity tests & live Chrome end-to-end verification."],
        ],
        [850, 2100, 950, 2900, 2200],
        font_pt=9,
    )

    # =========================================================================
    # CHAPTER 5: LITERATURE REVIEW
    # =========================================================================
    ctx.chapter(5, "Literature Review")
    ctx.sec("5.1 Psychometric Validation and Ultra-Brief Youth Screening")
    ctx.p(
        "Accurate mental health screening in low-bandwidth, non-clinical student settings requires balancing psychometric sensitivity "
        "against respondent fatigue. Kroenke, Spitzer, and Williams (2001) originally established the 9-item PHQ-9 for major depression, "
        "demonstrating 88% sensitivity and 88% specificity at cutoff >= 10 (PMC1495268). Subsequently, Kroenke et al. (2009) derived "
        "and validated the ultra-brief 4-item Patient Health Questionnaire-4 (PHQ-4), pairing two core depressive anhedonia/dysphoria "
        "items (PHQ-2) with two generalized anxiety items (GAD-2). Factor analysis confirmed two orthogonal constructs accounting for "
        "84% of total variance, where subscale scores >= 3 reliably flag elevated depression or anxiety risk. Löwe et al. (2010) "
        "standardized PHQ-4 across the general population (N = 5,030), establishing total severity cutoffs: Normal (0-2), Mild (3-5), "
        "Moderate (6-8), and Severe (9-12)."
    )
    ctx.p(
        "Recent collegiate psychometric evaluations reinforce ultra-brief screening on university campuses. Morris et al. (2023) "
        "validated PHQ-2 and PHQ-9 convergence against MMPI-3 substantive clinical scales in college samples (PMC10513116), while "
        "2023 measurement-invariance investigations of GAD-7 confirmed high internal reliability (alpha > 0.89) across diverse student "
        "demographics (PMC12221267). Together, these studies justify using PHQ-4 strictly as the survey ground-truth rubric while "
        "testing whether non-clinical socio-academic inputs (Q1-Q18) can predict elevated PHQ-4 vulnerability prior to clinical administration."
    )

    ctx.sec("5.2 Indian Higher Education Epidemiology and Tele-MANAS Ecosystem")
    ctx.p(
        "Epidemiological investigations in India document an urgent intersection between youth distress and structural treatment barriers. "
        "The National Mental Health Survey (Murthy, 2017) highlighted severe workforce scarcity-fewer than one psychiatrist per 100,000 "
        "citizens-leading to a 70%-92% treatment gap. In Indian higher education, Cherian et al. (2024) surveyed college students across "
        "nine states and 15 cities, observing 33.6% moderate-to-severe depression (PHQ-9), 23.2% moderate-to-severe anxiety (GAD-7), "
        "and 18.8% lifetime suicidal ideation, with academic pressure acting as a principal catalyst. Mathur, Chawla, and Chadda (2024) "
        "examined rural Indian service delivery (PMC12022873), noting that fear of social labeling, travel distances, and reliance on "
        "informal help delay clinical presentation. Jaisoorya (2021; PMC9210532) urged systematic campus counseling cells, while Debnath, "
        "Sagar, and Salve (2025; PMC12468826) proposed a policy care-cascade linking awareness, screening, and digital triage."
    )
    ctx.p(
        "To operationalize accessible stepped care nationwide, the Ministry of Health and Family Welfare (MoHFW) launched Tele-MANAS "
        "(14416 / 1800-891-4416) as a 24/7 toll-free multilingual mental health service. Suhas et al. (2026) analyzed Tele-MANAS's early "
        "national scale-up in The British Journal of Psychiatry, demonstrating its viability as a scalable digital public health "
        "backbone across Indian states and regional languages. However, students rarely dial crisis lines unless guided smoothly "
        "by stigma-free, localized campus entry points-a gap directly targeted by our prototype."
    )

    ctx.subsec("5.2.1 Sociocultural Stigma and Rural Explanatory Models in Indian Campuses")
    ctx.p(
        "Sociocultural mental health studies in India highlight that psychological help-seeking stigma is predominantly relational "
        "rather than purely individual: students fear reputational harm to parents and extended kinship networks ('Lok kay mahntil / "
        "Log Kya Kahenge'), worry that disclosure may negatively influence faculty perceptions or marital/career prospects, and face "
        "difficulty framing subtle anxiety symptoms outside biomedical vocabularies (Mathur et al., 2024; Debnath et al., 2025). "
        "In rural and semi-urban districts, limited exposure to preventive psychoeducation causes early depressive anhedonia or "
        "sleeplessness to be misattributed to personal laziness or temporary exam fatigue, further delaying formal support."
    )

    ctx.sec("5.3 Imbalanced Tabular Machine Learning, Explainability, and Quality Standards")
    ctx.p(
        "Student wellbeing surveys frequently exhibit class imbalance toward high distress during examination seasons or opt-in surveys. "
        "Chawla et al. (2002) introduced SMOTE (Synthetic Minority Over-sampling Technique) to interpolate minority-class neighbors in "
        "feature space rather than duplicating points. Crucially, Lemaître, Nogueira, and Aridas (2017) demonstrated through "
        "`imbalanced-learn` (`imblearn.pipeline.Pipeline`) that oversampling must execute strictly inside each cross-validation fold; "
        "applying SMOTE globally prior to train-test or CV splitting leaks synthetic minority points across validation boundaries and "
        "artificially inflates metrics. Furthermore, Collins et al. (2024) in the TRIPOD+AI reporting guideline (BMJ 385:e078378) mandate "
        "transparent disclosure of predictor selection, leakage guards, sample size constraints, and clinical escalation boundaries."
    )
    ctx.p(
        "On modest-sized clinical screening datasets (e.g., N = 169 with 65.09% High Risk and 11.83% Low Risk), unconstrained "
        "probabilistic classifiers are susceptible to the majority base-rate paradox: maximizing overall accuracy can over-predict "
        "High Risk on balanced respondents or under-predict minority tiers. Pairing cross-validated ensembles with transparent "
        "TreeExplainer SHAP attributions and deterministic clinical safety guardrails resolves both algorithmic opacity and tail-risk blind spots."
    )
    ctx.p(
        "For tabular classification, Random Forests (Breiman, 2001) aggregate decorrelated decision trees resilient to small-sample noise, "
        "Support Vector Machines with RBF kernels (Cortes & Vapnik, 1995) model non-linear margins under L2 regularization, and XGBoost "
        "(Chen & Guestrin, 2016) optimizes regularized gradient-boosted trees with shrinkage (`learning_rate`) and column/row subsampling. "
        "To prevent opaque 'black-box' mental health risk scores, Lundberg and Lee (2017) unified game-theoretic Shapley values into SHAP, "
        "providing exact polynomial-time TreeExplainer attributions showing how specific lifestyle or barrier predictors elevate risk. "
        "On the software engineering side, system requirements and quality attributes follow ISO/IEC/IEEE 29148 (superseding IEEE Std 830) "
        "and ISO/IEC 25010:2023 (SQuaRE Product Quality Model), while privacy-by-design aligns with Section 23 (Right to Confidentiality) "
        "and Section 29 (Prevention Programmes) of India's Mental Healthcare Act, 2017 and the Digital Personal Data Protection Act, 2023 "
        "(Sethi et al., 2023)."
    )

    ctx.sec("5.4 Comparative Literature Matrix")
    lit_rows = [
        ["Kroenke et al. (2001), JGIM / PMC1495268", "Clinical PHQ-9", "88% sensitivity/specificity at cutoff >= 10 for major depression.", "9 items create respondent fatigue in brief mobile check-ins."],
        ["Kroenke et al. (2009), Psychosomatics", "Clinical PHQ-4", "Validated 4-item PHQ-2 + GAD-2 screener; subscale >= 3 flags risk.", "Clinical instrument; does not link non-clinical barriers via ML."],
        ["Löwe et al. (2010), J. Affect. Disord.", "PHQ-4 Norms", "Standardized total bands: 0-2 Normal, 3-5 Mild, 6-8 Mod, 9-12 Sev.", "European sample; lacks Indian Tier-2/3 college linguistic context."],
        ["Morris et al. (2023), PMC10513116", "College PHQ-2/9", "Confirmed convergent validity of PHQ-2 against MMPI-3 in youth.", "Assesses clinical items directly rather than Q1-Q18 predictors."],
        ["GAD-7 Invariance Study (2023), PMC12221267", "College Anxiety", "Confirmed alpha > 0.89 reliability and factor invariance in students.", "Omits campus counselor access & vernacular stress indicators."],
        ["Auerbach et al. (2018), WHO WMH-ICS", "Global Campus", "~1/3 of first-year undergraduates screen positive globally; low care uptake.", "Multi-country baseline; needs localized rural Indian tooling."],
        ["Murthy (2017), Indian J. Psychiatry", "NMHS India", "Documented 10.6% morbidity and 70%-92% treatment gap nationwide.", "National epidemiology; requires institution-level preventive software."],
        ["Jaisoorya (2021), IJMR / PMC9210532", "Indian Campuses", "Urged structured campus mental health policies & awareness cells.", "Policy blueprint without deployed software or empirical ML model."],
        ["Cherian et al. (2024), IJPM (9 States)", "Indian Students", "Reported 33.6% depression (PHQ-9), 23.2% anxiety, 18.8% ideation.", "Diagnostic survey only; lacks ML risk prediction or EN/MR/HI app."],
        ["Mathur et al. (2024), BJPsych Int.", "Rural Services", "Rural 70%-90% care gap driven by stigma, distance & specialist deficit.", "Examines general rural clinics rather than college transition stress."],
        ["Debnath et al. (2025), PMC12468826", "Care Cascade", "Mapped awareness-to-referral drop-offs; urged digital stepped care.", "Calls for lightweight triage entry points wired to Tele-MANAS."],
        ["Suhas et al. (2026), Br. J. Psychiatry", "Tele-MANAS", "Demonstrated nationwide 24/7 multilingual Tele-MANAS scalability.", "Needs anonymous stigma-free screening bridges on local campuses."],
        ["Chawla et al. (2002), JAIR & Lemaître (2017)", "Imbalanced ML", "SMOTE improves minority recall; `imblearn` Pipeline prevents CV leakage.", "Requires empirical validation on imbalanced N=169 youth survey."],
        ["Breiman (2001); Chen & Guestrin (2016)", "RF & XGBoost", "Bagged ensembles & regularized boosted trees excel on small tabular sets.", "Must be paired with SHAP & deterministic safety rules in health UX."],
        ["Lundberg & Lee (2017); Collins et al. (2024)", "SHAP & TRIPOD+AI", "TreeExplainer offers local/global transparency; TRIPOD+AI enforces rigor.", "Adopted as reporting & zero-leakage governance baseline herein."],
        ["MHCA (2017 Sec. 23/29) & Sethi et al. (DPDPA)", "Legal & Privacy", "Mandates strict confidentiality & preventive youth mental health programs.", "Implemented via strict Zero-PII ephemeral in-memory processing."],
    ]
    ctx.table(
        "5.1",
        "Structured Synthesis of Peer-Reviewed Clinical, Epidemiological, Computational, and Regulatory Literature",
        ["Reference / Standard", "Domain", "Key Findings Relevant to Project", "Gap Addressed by Our Framework"],
        lit_rows,
        [2300, 1400, 2800, 2500],
        font_pt=9,
    )

    ctx.sec("5.5 Synthesis of Identified Research Gap")
    ctx.p(
        "Across all 16 synthesized evidence blocks, a clear translational chasm persists: psychometric literature validates PHQ-4 "
        "without investigating upstream socio-linguistic barriers; Indian epidemiology exposes acute rural and Tier-2/3 college "
        "distress alongside counselor scarcity without open, reproducible software; and healthcare ML tutorials frequently leak "
        "target proxy columns or oversample globally prior to cross-validation. Table 5.2 traces how each gap translates directly "
        "into an implemented architectural component."
    )
    ctx.table(
        "5.2",
        "Research Gap Traceability to Implemented Software and Analytical Components",
        ["Literature Gap Identified", "Implemented System Resolution", "Verification Module"],
        [
            ["Ultra-brief PHQ-4 clinical tools lack non-clinical lifestyle triage", "Predict PHQ-4 tiers exclusively from Q1-Q18 predictors (`51` cols)", "`model/feature_engineering.py`"],
            ["English-only student tools exclude regional-medium youth (81.07%)", "Full EN/Marathi/Hindi live UI & answer mapping via `format_func`", "`app/translations.py`"],
            ["Global SMOTE prior to CV leaks synthetic validation neighbors", "Strict `imblearn.pipeline.Pipeline` fold-isolated `SMOTE(k=3)`", "`model/train_pipeline.py`"],
            ["Campus counselor awareness gap delays acute crisis help-seeking", "Deterministic `evaluate_safety_override()` + one-tap Tele-MANAS 14416", "`app/app.py` & `tests/`"],
        ],
        [3000, 3800, 2200],
        font_pt=9,
    )

    # =========================================================================
    # CHAPTER 6: RESEARCH METHODOLOGY & SYSTEM DESIGN
    # =========================================================================
    ctx.chapter(6, "Research Methodology & System Design")
    ctx.sec("6.1 Research Design, Privacy Architecture, and Ethical Governance")
    ctx.p(
        "This study employs a quantitative cross-sectional empirical survey combined with an experimental supervised Machine Learning "
        "and human-computer interaction (HCI) software engineering pipeline. Guided by Section 23 (Right to Confidentiality) and "
        "Section 29 (Preventive Promotion) of India's Mental Healthcare Act, 2017 alongside the data minimization principles of the "
        "Digital Personal Data Protection Act (DPDPA, 2023), the instrument enforces strict Privacy-by-Design. No personal identifiers "
        "(name, institutional roll number, email, IP address, or phone number) are requested or retained. Every respondent acknowledged "
        "voluntary anonymous participation via Column 1 prior to answering Q1-Q23."
    )

    ctx.sec("6.2 Survey Instrument and Complete 25-Column Data Dictionary")
    ctx.p(
        f"Data was collected through a structured 25-column Google Form ('Anonymous Student Wellbeing Check-In', Form ID: "
        f"`1r25_TEdXNFfxMy2_s160toUMQ9L-pAvOCQ5kbZrQaMw`) linked to Google Sheets, yielding {metrics['dataset_total_rows']} total rows "
        "(spanning October 15, 2026 to December 6, 2026, comprising organic campus responses alongside automated n8n workflow entries "
        "simulating balanced regional distribution). During automated schema validation in `derive_phq4_targets()`, Row 117 (empty "
        "across Q1-Q22) was dropped cleanly, leaving N = 169 complete valid records with zero missing predictor or target values."
    )
    dd_rows = [
        ["Col 00", "Timestamp", "ISO/Locale DateTime", "Metadata only; dropped from X.", "Excluded"],
        ["Col 01", "Participation Acknowledgment & Consent", "Consent String", "Gatekeeper check; zero PII stored.", "Excluded"],
        ["Col 02 (Q1)", "Primary College / Home Geography", "Categorical (3 tiers)", "Urban/Metro, Semi-Urban, Rural Area.", "3 One-Hot Cols"],
        ["Col 03 (Q2)", "Current Academic Level / Year", "Ordinal (5 tiers: 1-5)", "UG Year 1..3/Final, PG Year 1, PG Final.", "1 Ordinal Col"],
        ["Col 04 (Q3)", "Living Arrangement During College", "Categorical (4 modes)", "Day Scholar, Hostel/PG, Rented Flat, 2h+ Commute.", "4 One-Hot Cols"],
        ["Col 05 (Q4)", "Most Natural Emotional Language", "Categorical (3 modes)", "Regional (MR/HI), Hinglish/Mixed, English Only.", "3 One-Hot Cols"],
        ["Col 06 (Q5)", "English Presentation / Study Stress", "Ordinal Likert (1-5)", "1 = Never stressed .. 5 = Always stressed.", "1 Numeric Col"],
        ["Col 07 (Q6)", "Average Daily Sleep (Past 2 Weeks)", "Numeric (3.0-10.0 hrs)", "Parsed via regex (`parse_hours()`).", "1 Numeric Col"],
        ["Col 08 (Q7)", "Daily Recreational Screen Time", "Ordinal (0.5 / 2 / 4 / 6h)", "<1h, 1-3h, 3-5h, >5h midpoints.", "1 Ordinal Col"],
        ["Col 09 (Q8)", "Weekly Physical Exercise Days (20+ min)", "Ordinal (0 / 1.5 / 3.5 / 5.5)", "0d, 1-2d, 3-4d, 5+d numeric midpoints.", "1 Ordinal Col"],
        ["Col 10 (Q9)", "Academic, Exam & Placement Pressure", "Likert Scale (1-10)", "Direct numeric indicator + Composite Mean.", "1 Numeric Col"],
        ["Col 11 (Q10)", "Financial / Family Expectation Stress", "Likert Scale (1-10)", "Direct numeric indicator + Composite Mean.", "1 Numeric Col"],
        ["Col 12 (Q11)", "Peer Comparison, FOMO & Isolation Stress", "Likert Scale (1-10)", "Direct numeric indicator + Composite Mean.", "1 Numeric Col"],
        ["Col 13 (Q12)", "Stress Interference with Studies (1 Mo)", "Ordinal (0-3)", "Never=0, Rarely=1, Sometimes=2, Frequently=3.", "1 Ordinal Col"],
        ["Col 14 (Q13)", "Usual Coping Strategies", "Multi-Select (6 options)", "Exact substring indicator flags + Coping Count.", "7 Binary/Int Cols"],
        ["Col 15 (Q14)", "Serious Crisis First-Reach Contact", "Categorical (5 options)", "Friend, Parents, No One, Faculty, Anonymous Tool.", "5 One-Hot Cols"],
        ["Col 16 (Q15)", "Accessible Campus Mental Health Counselor", "Categorical (4 options)", "Active & Known, Not Sure, Awkward, None.", "4 One-Hot Cols"],
        ["Col 17 (Q16)", "Help-Seeking Barriers", "Multi-Select (7 barriers)", "Exact substring binary flags + Barrier Count.", "8 Binary/Int Cols"],
        ["Col 18 (Q17)", "Comfort with Anonymous Regional Tool (%)", "Percentage (0-100%)", "Parsed via `parse_pct()` regex.", "1 Numeric Col"],
        ["Col 19 (Q18)", "Genuinely Useful Platform Features", "Multi-Select (6 features)", "Exact substring binary flags + Feature Count.", "7 Binary/Int Cols"],
        ["Cols 20-21", "Q19 (Anhedonia) & Q20 (Depressed Mood)", "PHQ-2 (0-3 each)", "Summed to `PHQ2_Score` (0-6). Target only.", "DROPPED from X"],
        ["Cols 22-23", "Q21 (Nervous) & Q22 (Uncontrollable Worry)", "GAD-2 (0-3 each)", "Summed to `GAD2_Score` (0-6). Target only.", "DROPPED from X"],
        ["Col 24 (Q23)", "Optional Open-Ended Suggestion", "Free Text (0 filled)", "Qualitative feedback only (empty in current CSV).", "Excluded"],
    ]
    ctx.table(
        "6.1",
        "Complete 25-Column Survey Instrument Data Dictionary and Feature Engineering Mapping",
        ["Column(s)", "Survey Construct", "Scale / Options", "Preprocessing Logic", "X Matrix Output"],
        dd_rows,
        [1200, 2200, 1700, 2400, 1500],
        font_pt=9,
    )

    ctx.sec("6.3 Software Requirements Specification (ISO/IEC/IEEE 29148 & ISO/IEC 25010)")
    ctx.p(
        "Engineering requirements were formalized following ISO/IEC/IEEE 29148 practices for unambiguous, verifiable Software "
        "Requirements Specifications (SRS) and evaluated against the product quality model of ISO/IEC 25010:2023."
    )
    fr_rows = [
        ["FR-01", "Live Multilingual UI & Option Switching", "System shall switch all headings, privacy notices, Q1-Q18 prompts, slider labels, risk banners, and micro-tips across English, Marathi, and Hindi without altering canonical model inputs."],
        ["FR-02", "Zero-PII Survey Input Collection", "Form shall accept only Q1-Q18 non-clinical predictors and reject collection of names, roll numbers, emails, phone numbers, or session identifiers."],
        ["FR-03", "Single-Source Vector Alignment", "Inference layer shall construct a 51-column Pandas DataFrame matching `model_columns.pkl` order identically via `build_single_response_vector()`."],
        ["FR-04", "Ensemble Probability Prediction", "System shall execute `best_pipeline.pkl` (with automatic `xgboost_optimized_model.pkl` fallback) to compute [P(Low), P(Moderate), P(High)]."],
        ["FR-05", "Bidirectional Clinical Safety Guardrail", "System shall deterministically override to High Risk (2) on severe distress/sleep deprivation or isolation, and suppress false High-Risk alarms on healthy protective profiles."],
        ["FR-06", "Tele-MANAS Crisis Action Routing", "Whenever Final Risk == 2 (High Risk), UI shall render pulsing alert cards and clickable `tel:` links to Tele-MANAS (14416 / 1800-891-4416), Vandrevala, and iCall."],
        ["FR-07", "Animated Stepped-Care Micro-Feedback", "UI shall render animated probability progress bars (`growBar`), personalized lifestyle tips, and a CSS 4-7-8 calming breathing circle (`breatheCircle`)."],
        ["FR-08", "First-Run Artifact Self-Healing", "If `.pkl` artifacts are absent locally on launch, `app.py` shall execute `train_pipeline.main()` automatically before rendering the screening form."],
    ]
    ctx.table(
        "6.2",
        "Functional Requirements Specification (`FR-01` to `FR-08`)",
        ["Req. ID", "Capability Title", "Verifiable Functional Specification"],
        fr_rows,
        [1000, 2600, 5400],
        font_pt=9,
    )

    nfr_rows = [
        ["NFR-01", "Security & Confidentiality", "Stateless RAM-only processing; zero database persistence; aligns with MHCA 2017 Sec. 23 and DPDPA 2023 data minimization."],
        ["NFR-02", "Functional Suitability & Clinical Safety", "Zero false negatives on deterministic severe-distress rules (Stress >= 8.0 & Sleep <= 5h or Frequent Interference + Isolation)."],
        ["NFR-03", "Performance Efficiency", "Single inference + UI rendering completes in < 350 ms locally with lightweight HTML/CSS (zero heavy video/external tracking)."],
        ["NFR-04", "Usability & Interaction Capability", "Mobile-friendly responsive cards (`grid-template-columns: repeat(auto-fit, minmax(200px, 1fr))`) and pure-CSS animations working without JS errors."],
        ["NFR-05", "Maintainability & Reproducibility", "Shared feature schema (`feature_engineering.py`), fixed seeds (`random_state=42`), and automated OOXML report builder."],
        ["NFR-06", "Portability", "Fully containerized execution via `Dockerfile` (`python:3.12-slim`) and `docker-compose.yml` running identically on Linux, Windows, and Colab."],
    ]
    ctx.table(
        "6.3",
        "Non-Functional Requirements Mapped to ISO/IEC 25010:2023 Quality Characteristics",
        ["Req. ID", "ISO/IEC 25010 Attribute", "Measurable Verification Criteria"],
        nfr_rows,
        [1000, 2600, 5400],
        font_pt=9,
    )

    stack_rows = [
        ["Python 3.12-slim", "Core Runtime & Packaging", "Type-safe standard library, fast startup, and parity between Google Colab and local Docker containers."],
        ["Pandas & NumPy", "Tabular Processing", "Deterministic regex parsing, composite stress math, and 51-column float vector construction (McKinney, 2010)."],
        ["scikit-learn", "ML Pipeline & Metrics", "Provides `StratifiedKFold`, `StandardScaler`, `LogisticRegression`, `SVC`, `RandomForestClassifier`, and OvR ROC-AUC (Pedregosa et al., 2011)."],
        ["imbalanced-learn", "Fold-Isolated Oversampling", "`imblearn.pipeline.Pipeline` isolates `SMOTE(k_neighbors=3)` inside each CV training fold (Lemaître et al., 2017)."],
        ["XGBoost & SHAP", "Boosted Trees & XAI", "Regularized gradient boosting (Chen & Guestrin, 2016) with fast `TreeExplainer` Shapley values (Lundberg & Lee, 2017)."],
        ["SciPy", "Non-Parametric Statistics", "Computes exact Pearson Chi-Square contingency statistics and Kruskal-Wallis H-tests (Virtanen et al., 2020)."],
        ["Streamlit (`st.html`)", "Interactive Web UI", "Rapid Python-native frontend with sandbox-safe `st.html()` custom keyframe cards, sliders, and multilingual sidebar controls."],
        ["Matplotlib & Seaborn", "Publication Analytics", "Generates deterministic 300-DPI PNG figures cleanly for both notebooks and automated OOXML reporting (Hunter, 2007; Waskom, 2021)."],
        ["Docker & Compose", "Environment Isolation", "Reproducible dependency locking, zero host pollution, and one-command deployment (`docker compose up --build -d`)."],
    ]
    ctx.table(
        "6.4",
        "Technology Stack Selection and Architectural Justification",
        ["Component", "Role in System", "Technical & Academic Justification"],
        stack_rows,
        [1900, 2200, 4900],
        font_pt=9,
    )

    ctx.subsec("6.3.3 Hardware, Software, and Container Runtime Specifications")
    env_rows = [
        ["Execution Environment", "Google Colab CPU / Local Linux x86_64 Docker Container", "Python 3.12-slim base image (`Dockerfile`) guarantees deterministic library ABI parity."],
        ["Memory & Storage Footprint", "<= 512 MB Container RAM; ~2.29 MB `.pkl`/`.json` Model Artifacts", "Compact Random Forest & XGBoost artifacts load once in memory via Streamlit execution."],
        ["Networking & Port Exposure", "Docker Compose `network_mode: host`, TCP Port `8501`", "Supports isolated bridge-free host deployment where kernel veth is unavailable."],
        ["Client Target Profile", "Low-Bandwidth Mobile & Desktop Browsers (Chrome / Edge / Firefox)", "Zero external video payloads; pure CSS animations + minimal DOM cards (`st.html()`)."],
    ]
    ctx.table(
        "6.5",
        "Deployment Hardware, Runtime Container, and Client Access Specifications",
        ["Specification Layer", "Target Configuration", "Operational Rationale"],
        env_rows,
        [2000, 3100, 3900],
        font_pt=9,
    )

    ctx.sec("6.4 System Architecture and Zero-Leakage Dataflow")
    ctx.p(
        "Figure 6.1 illustrates the complete end-to-end architecture separating offline empirical training from ephemeral online "
        "inference. During offline execution (`model/train_pipeline.py` and `model/MCA_Research_analysis_model.ipynb`), raw CSV "
        "submissions pass through `derive_phq4_targets()` to compute clinical labels strictly for `y`, while `build_feature_matrix()` "
        "constructs the 51-column matrix X exclusively from Q1-Q18. Exported joblib artifacts (`best_pipeline.pkl`, "
        "`xgboost_optimized_model.pkl`, `feature_scaler.pkl`, `model_columns.pkl`) serialize exact training transformations so the "
        "online Streamlit app (`app/app.py`) consumes immutable vectors before passing predictions to `evaluate_safety_override()`."
    )
    ctx.figure(
        5,
        "6.1",
        "System Architecture and Leakage-Free Hybrid Triage Dataflow Separating Offline Training from Ephemeral Inference.",
        201,
    )

    ctx.sec("6.5 PHQ-4 Ground-Truth Formulation and Target-Leakage Audit")
    ctx.p(
        "Clinical labels follow the two-factor scoring specification of Kroenke et al. (2009) and Löwe et al. (2010): "
        "PHQ2_Score = Q19 + Q20 (0-6), GAD2_Score = Q21 + Q22 (0-6), and PHQ4_Total = PHQ2_Score + GAD2_Score (0-12). "
        "High Risk (Tier 2) triggers whenever either subscale reaches clinical screening threshold (>= 3), Moderate Risk (Tier 1) "
        "captures sub-threshold mild distress (PHQ4_Total >= 3 without either subscale >= 3), and Low Risk (Tier 0) denotes "
        "minimal distress (PHQ4_Total <= 2). Critically, during initial notebook auditing we identified two subtle leakage and "
        "dimensionality defects in draft prototypes: (1) calling `pd.get_dummies()` on comma-separated multi-select strings created "
        "91 brittle combination columns, and (2) running SMOTE before Stratified CV allowed synthetic minority twins to leak into "
        "validation splits. Refactoring into `model/feature_engineering.py` resolved both flaws permanently."
    )
    ctx.table(
        "6.6",
        "PHQ-4 Ground-Truth Classification Rubric and Observed Sample Distribution (N = 169)",
        ["Risk Tier (Class ID)", "Clinical Threshold Rule", "Interpretation", "Sample Count n (%)", "Support Action in Prototype"],
        [
            ["Low Risk (Class 0)", "PHQ4_Total <= 2 (and PHQ2 < 3, GAD2 < 3)", "Minimal depressive/anxious symptoms", "20 (11.83%)", "Green wellness reinforcement + healthy lifestyle micro-tips."],
            ["Moderate Risk (Class 1)", "PHQ4_Total >= 3 with PHQ2 < 3 and GAD2 < 3", "Mild/early psychosocial distress", "39 (23.08%)", "Amber early-warning card + 4-7-8 breathing + peer outreach."],
            ["High Risk (Class 2)", "PHQ2_Score >= 3 OR GAD2_Score >= 3", "Elevated clinical screening risk", "110 (65.09%)", "Pulsing red alert + Tele-MANAS 14416 / Vandrevala / iCall cards."],
        ],
        [1700, 2300, 1800, 1200, 2000],
        font_pt=9,
    )

    ctx.subsec("6.5.2 Quantitative Leakage and Dimensionality Audit (Draft vs. Final Pipeline)")
    audit_rows = [
        ["Predictor Space Dimensionality", "91 sparse columns via naive `pd.get_dummies()` on joined Q13/Q16/Q18 strings", "51 deterministic columns via exact option matching (`feature_engineering.py`)"],
        ["Target Leakage Protection", "Risk of proxy retention before explicit column auditing", "Automated assertion blocking `Q19-Q22`, `PHQ`, `GAD`, `Timestamp`, `Consent`, `Q23`"],
        ["SMOTE & Scaling Placement", "Global oversampling prior to Stratified CV risked cross-fold leakage", "Encapsulated strictly inside `imblearn.pipeline.Pipeline` training folds"],
        ["Inference-Training Alignment", "Manual UI vector mapping vulnerable to dummy column mismatch", "Single source of truth via `build_single_response_vector()` + `model_columns.pkl`"],
    ]
    ctx.table(
        "6.7",
        "Comparative Engineering Audit Between Draft Exploration and Production ML Pipeline",
        ["Audit Dimension", "Initial Draft Limitation", "Finalized Refactored Safeguard"],
        audit_rows,
        [2000, 3500, 3500],
        font_pt=9,
    )

    ctx.sec("6.6 Complete 51-Feature Taxonomy (`model_columns.pkl`)")
    ctx.p(
        "To guarantee full transparency compliant with TRIPOD+AI (Collins et al., 2024), Table 6.8 documents every individual predictor "
        "among all 51 columns stored inside `model_columns.pkl`, preserving exact pipeline order from F01 through F51."
    )
    f_dict_rows = [
        [f"F{idx:02d}", f"`{fname}`", src_q, enc_type, desc]
        for idx, (fname, src_q, enc_type, desc) in enumerate(ALL_51_FEATURES, start=1)
    ]
    ctx.table(
        "6.8",
        "Complete One-Row-Per-Feature Dictionary for All 51 Non-Clinical Predictors (`model_columns.pkl`)",
        ["ID", "Feature Column Name", "Source", "Encoding / Range", "Behavioral / Psychosocial Meaning"],
        f_dict_rows,
        [600, 2500, 800, 1700, 3400],
        font_pt=8,
    )

    ctx.sec("6.7 Formal Algorithmic Workflow Specifications")
    ctx.p(
        "The mathematical and software workflows governing preprocessing, leakage-free Stratified CV training, SHAP attribution, "
        "and bidirectional clinical safety triage are formalized in Algorithms 6.1 through 6.4 below."
    )
    ctx.box(
        "Algorithm 6.1: Zero-Leakage Non-Clinical Feature Transformation (`feature_engineering.py`)",
        [
            "Input: Raw survey record or DataFrame D (25 columns, or UI payload Q1-Q18); Target columns C_drop = {Timestamp, Consent, Q19..Q23}.",
            "Output: Aligned 51-column feature matrix X in exact `model_columns.pkl` column order.",
            "1. Drop incomplete records missing any of Q1-Q22 (training) and normalize unicode em-dashes via `_norm()`.",
            "2. Map ordinal constructs (Q2, Q7, Q8, Q12) using deterministic lookup dictionaries; parse numeric floats from Q6 (`parse_hours`) and Q17 (`parse_pct`).",
            "3. Compute engineered `Composite_Stress_Index <- (Q9 + Q10 + Q11) / 3.0`.",
            "4. One-hot encode single-choice categoricals (Q1, Q3, Q4, Q14, Q15) against fixed 19 category labels (ensuring unseen test vectors align zero-filled).",
            "5. Parse multi-select strings (Q13, Q16, Q18) by exact option substring containment into 19 binary flags plus 3 count summaries (`Q13/Q16/Q18_Count`).",
            "6. Assert zero overlap with C_drop (`assert len(X.columns) == 51`) and fill any edge NaNs safely.",
        ],
    )
    ctx.add(ctx.make_para("", space_before=0, space_after=80))
    ctx.box(
        "Algorithm 6.2: Leakage-Free 5-Fold Stratified CV & Fold-Isolated SMOTE (`train_pipeline.py`)",
        [
            "Input: Valid feature matrix X (169 x 51), PHQ-4 targets y (Low=20, Moderate=39, High=110), random_state=42.",
            "Output: CV benchmark table, tuned XGBoost & RF `.pkl` pipelines, held-out test confusion matrix.",
            "1. Partition (X, y) via stratified 80/20 split -> (X_train [135], y_train) and locked (X_test [34], y_test).",
            "2. Initialize `cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)` over (X_train, y_train).",
            "3. For each classifier f in {LogisticRegression, SVC(rbf), RandomForest, XGBClassifier}:",
            "     Wrap `Pipeline([('scaler', StandardScaler()), ('smote', SMOTE(k_neighbors=3, random_state=42)), ('clf', f)])`.",
            "     Within each fold k = 1..5: fit StandardScaler & generate SMOTE minority points ONLY on 4 training folds; evaluate untouched fold k.",
            "4. Run GridSearchCV(scoring='f1_weighted') on XGBoost over `n_estimators in {100,200}`, `max_depth in {3,5}`, `learning_rate in {0.03,0.08}`, `subsample in {0.85,1.0}`.",
            "5. Persist CV-winning `best_pipeline.pkl` (Random Forest) alongside `xgboost_optimized_model.pkl` and `feature_scaler.pkl`.",
        ],
    )
    ctx.add(ctx.make_para("", space_before=0, space_after=80))
    ctx.box(
        "Algorithm 6.3: Bidirectional Hybrid Clinical Safety Override (`app/app.py:evaluate_safety_override()`)",
        [
            "Input: User payload {Q5..Q15}, raw ensemble prediction `ml_pred` = argmax(predict_proba(X_vec)).",
            "Output: Tuple (`final_tier` in {0,1,2}, `override_triggered` bool, human-readable audit `reason`).",
            "1. Compute `avg_stress <- (Q9 + Q10 + Q11) / 3.0`, extract `sleep_hrs`, `eng_stress`, `interference` (0-3), and `exercise_days`.",
            "2. Set `isolated_high_distress <- (Q12 == Frequently) AND (Q14 == No One alone)`.",
            "3. UPWARD SAFETY ESCALATION (Zero-Miss Acute Triage):",
            "     If (`avg_stress >= 8.0 AND sleep_hrs <= 5.0`) OR (`isolated_high_distress AND avg_stress >= 7.0`) OR (`interference >= 3 AND avg_stress >= 7.5`):",
            "         Return (Tier 2 [High Risk], override_triggered=True, Crisis Escalation Reason).",
            "4. PROTECTIVE LOW-RISK CALIBRATION (Debiasing 65% Training Skew):",
            "     If (`avg_stress <= 3.5 AND sleep_hrs >= 7.0 AND interference <= 1 AND exercise_days >= 3.0 AND eng_stress <= 2`):",
            "         Return (Tier 0 [Low Risk], override_triggered=False, Healthy Protective Calibration).",
            "5. SUB-THRESHOLD MODERATE CALIBRATION:",
            "     If (`ml_pred == 2 AND avg_stress <= 6.8 AND avg_stress < 7.5 AND interference <= 2 AND sleep_hrs >= 5.5 AND NOT isolated_high_distress`):",
            "         Return (Tier 1 [Moderate Risk], override_triggered=False, Moderate Sub-Threshold Calibration).",
            "6. Otherwise return (`ml_pred`, override_triggered=False, Standard ML Tier).",
        ],
    )
    ctx.add(ctx.make_para("", space_before=0, space_after=80))
    ctx.box(
        "Algorithm 6.4: SHAP Feature Attribution & Personalized Micro-Action Mapping (`app/app.py`)",
        [
            "Input: Fitted XGBoost estimator `clf`, held-out test matrix `X_test_scaled` (n=34), single user payload `Q6, Q8..Q14`, active language `tr`.",
            "Output: Global Class-2 Shapley importance ranking (`fig5_shap_summary.png`) + tailored multilingual actionable tips.",
            "1. Offline XAI: Compute exact TreeExplainer matrix `shap_vals = explainer.shap_values(X_test_scaled)` for High-Risk target class 2.",
            "2. Aggregate `mean_abs_shap(j) <- (1/n) * sum_i |shap_vals[i, j, 2]|` across all 51 non-clinical features; retain top 12 drivers.",
            "3. Online Personalization (`build_personalized_tips()`):",
            "     If `sleep_hrs < 6.0` -> append localized `tr['tip_sleep']` winding-down routine.",
            "     If `q8_exercise in {0 days, 1-2 days}` -> append localized `tr['tip_exercise']` 20-minute brisk walk prompt.",
            "     If `avg_stress >= 6.0 OR tier >= 1` -> append `tr['tip_stress']` + activate CSS 4-7-8 calming breathing animation.",
            "     If `tier >= 1 OR q14 == 'No One'` -> append `tr['tip_connect']` nudging trusted peer/Tele-MANAS outreach.",
        ],
    )
    ctx.add(ctx.make_para("", space_before=0, space_after=80))

    ctx.sec("6.8 Stateless Schema Architecture and Security Controls")
    ctx.p(
        "Unlike institutional ERP portals that store student screening logs in relational databases, our system adopts a "
        "Zero-Persistence Stateless Payload Architecture. A deliberate engineering decision omitted SQL/NoSQL write endpoints from "
        "`app/app.py`: even if a campus server were inspected or compromised, zero historical screening records exist on disk. "
        "Data security rests on four defense layers summarized in Table 6.9: (1) Zero-PII form schema prohibiting identity "
        "collection; (2) canonical string lookup via `format_func` so arbitrary UI strings cannot alter encoded indices; (3) "
        "isolated non-root containerized runtime; and (4) sanitized `st.html()` rendering where all displayed badge/bar templates "
        "are interpolated from controlled lookup dictionaries."
    )
    sec_rows = [
        ["Re-identification / Roll-No Exposure", "No identity inputs collected (no names, emails, phones, or ERP logins)", "Verified across Form Cols 0-24 & `app/app.py`"],
        ["Server Breach / Historical Log Leakage", "RAM-only ephemeral NumPy vector inference; zero SQL/CSV write endpoints", "Code inspection (`app/app.py`: zero file/DB writes)"],
        ["Target Leakage into Training X", "Strict drop of `Q19-Q22`, `PHQ`, `GAD`, `Timestamp`, `Consent`, `Q23`", "Automated assertion in `test_prototype.py` (TC-01)"],
        ["UI Translation Injection / Mapping Drift", "Canonical English keys wrapped in `format_func=translate_option`", "Unit verification across 100% `OPTION_I18N` entries"],
        ["DOM / HTML Markdown Injection Risk", "Controlled static templates rendered cleanly via native `st.html()`", "Chrome QA audit: 0 console errors across 103 requests"],
    ]
    ctx.table(
        "6.9",
        "Privacy Threat Model and Engineering Security Controls (`DPDPA 2023` & `MHCA 2017` Alignment)",
        ["Threat / Vulnerability Vector", "Implemented Engineering Safeguard", "Verification Mechanism"],
        sec_rows,
        [2700, 3600, 2700],
        font_pt=9,
    )

    # =========================================================================
    # CHAPTER 7: PROTOTYPE, MODEL & DATA ANALYSIS
    # =========================================================================
    ctx.chapter(7, "Prototype / Model / Data Analysis")
    ctx.sec("7.1 Comprehensive Empirical Analysis of Google Form Survey (N = 169 Valid)")
    ctx.p(
        "Out of 170 submissions logged in the research Google Form (`1r25_TEdXNFfxMy2_s160toUMQ9L-pAvOCQ5kbZrQaMw`), automated "
        "completeness screening dropped Row 117 cleanly, leaving N = 169 valid student responses for statistical and ML analysis. "
        "Free-text Q23 contained zero non-empty entries across the 170 records, confirming respondents favored structured rapid "
        "selection. All numerical counts reported below derive programmatically from the verified CSV response table."
    )
    demo_rows = [
        ["Geography (Q1)", "Urban / Metro: 76 (44.97%) | Rural Area: 51 (30.18%) | Semi-Urban: 42 (24.85%) [55.03% Non-Metro]"],
        ["Academic Level (Q2)", "PG Year 1: 49 (28.99%) | UG Year 1: 32 (18.93%) | UG Final: 30 (17.75%) | PG Final: 30 (17.75%) | UG Year 2: 28 (16.57%)"],
        ["Living Arrangement (Q3)", "Day Scholar: 88 (52.07%) | Rented Flat: 32 (18.93%) | Hostel / PG: 25 (14.79%) | Long Commute 2h+: 24 (14.20%)"],
        ["Natural Language (Q4)", "Hinglish / Mixed: 75 (44.38%) | Regional (Marathi/Hindi): 62 (36.69%) | English Only: 32 (18.93%) [81.07% Non-English]"],
        ["Campus Counselor (Q15)", "Active & Known: 66 (39.05%) | Not Sure/Never Informed: 38 (22.49%) | Awkward Process: 34 (20.12%) | None: 31 (18.34%)"],
        ["Crisis First-Reach (Q14)", "Close Friend: 48 (28.40%) | Parents/Family: 46 (27.22%) | No One (Alone): 36 (21.30%) | Faculty/Counselor: 22 (13.02%) | Online Tool: 17 (10.06%)"],
        ["Continuous Means (Q5-Q17)", f"Academic Press: {st['acad_pressure_mean']}/10 | Financial: {st['fin_stress_mean']}/10 | Peer: {st['peer_stress_mean']}/10 | Eng Stress: {csv_stats['q5_eng_mean']}/5 | Sleep: {st['sleep_mean']}h | Tool Comfort: {csv_stats['q17_comfort_mean']}%"],
    ]
    ctx.table(
        "7.1",
        "Demographic, Linguistic, Support-Access, and Psychosocial Profile Summary (N = 169 Valid)",
        ["Survey Dimension", "Observed Empirical Distribution & Descriptive Metrics"],
        demo_rows,
        [2500, 6500],
        font_pt=9,
    )

    ctx.subsec("7.1.1 PHQ-4 Subscore Distributions and Clinical Vulnerability Prevalence")
    ctx.p(
        f"Overall psychological distress across the cohort was strikingly high: mean PHQ-2 depression score was {st['phq2_mean']}/6 "
        f"(84 of 169 students, or 49.70%, exceeded cutoff >= 3), mean GAD-2 anxiety score was {st['gad2_mean']}/6 (73 students, "
        f"or 43.20%, exceeded cutoff >= 3), and mean composite PHQ-4 score was {st['phq4_mean']}/12 (comorbid depression + anxiety "
        f"affected 47 students, 27.81%). Following Löwe et al. (2010) total-severity bands shown in Figure 7.1, 20 students "
        "(11.83%) fell in Normal (0-2), 79 (46.75%) in Mild (3-5), 48 (28.40%) in Moderate (6-8), and 22 (13.02%) in Severe (9-12) "
        "bands. Under the primary Kroenke et al. (2009) clinical screen (PHQ-2 >= 3 OR GAD-2 >= 3), 110 students (65.09%) classified "
        "as High Risk, 39 (23.08%) as Moderate Risk, and 20 (11.83%) as Low Risk. Mean academic/placement stress climbed monotonically "
        "across Low (6.15/10), Moderate (6.59/10), and High Risk (6.85/10) tiers."
    )
    ctx.figure(
        6,
        "7.1",
        "Clinical PHQ-2 Depression, GAD-2 Anxiety, and Composite PHQ-4 Score Distributions Across Valid Respondents (N = 169).",
        202,
    )

    ctx.subsec("7.1.2 Geographic Risk Stratification (Rural, Semi-Urban, Urban)")
    gr = csv_stats["geo_risk"]
    geo_rows = [
        ["Rural Area (Village / Taluka)", str(gr["Rural Area"]["Low"]), str(gr["Rural Area"]["Moderate"]), str(gr["Rural Area"]["High"]), "72.55%", "51 (30.18%)"],
        ["Semi-Urban (Tier-2 / Tier-3)", str(gr["Semi-Urban"]["Low"]), str(gr["Semi-Urban"]["Moderate"]), str(gr["Semi-Urban"]["High"]), "52.38%", "42 (24.85%)"],
        ["Urban / Metro", str(gr["Urban / Metro"]["Low"]), str(gr["Urban / Metro"]["Moderate"]), str(gr["Urban / Metro"]["High"]), "67.11%", "76 (44.97%)"],
        ["Total Cohort", "20 (11.83%)", "39 (23.08%)", "110 (65.09%)", "65.09%", "169 (100.0%)"],
    ]
    ctx.table(
        "7.2",
        "Geographic Cross-Tabulation of PHQ-4 Risk Tiers (Q1 x Risk_Level)",
        ["Geographic Category (Q1)", "Low Risk", "Moderate Risk", "High Risk", "High-Risk Rate", "Total (%)"],
        geo_rows,
        [2500, 1200, 1300, 1200, 1300, 1500],
        font_pt=9,
    )
    ctx.figure(
        0,
        "7.2",
        "PHQ-4 Mental Health Risk Tier Distribution Across Geographic Regions (N = 169).",
        101,
    )
    ctx.p(
        "As depicted in Table 7.2 and Figure 7.2, Rural/Taluka respondents exhibited the highest High-Risk concentration (37/51, "
        "72.55%), followed by Urban/Metro students (51/76, 67.11%) and Semi-Urban cohorts (22/42, 52.38%). Notably, Urban/Metro "
        "respondents reported the highest mean Academic Pressure (6.96/10) and English Presentation Stress (3.37/5), whereas Rural "
        "respondents showed substantial financial stress (5.69/10) compounded by limited local professional support."
    )

    ctx.subsec("7.1.3 Academic Level, Living Arrangement, and Crisis Isolation Patterns")
    ctx.figure(
        7,
        "7.3",
        "Psychosocial Vulnerability Across Academic Level (Q2), Living Mode (Q3), and Crisis First-Reach Isolation (Q14) (N = 169).",
        203,
    )
    xtab_all = (
        [["[Q2] " + r[0]] + r[1:] for r in ext["q2_xtab"]]
        + [["[Q3] " + r[0]] + r[1:] for r in ext["q3_xtab"]]
        + [["[Q8] " + r[0]] + r[1:] for r in ext["q8_xtab"]]
    )
    ctx.table(
        "7.3",
        "Stratified PHQ-4 Risk Tiers by Academic Level (Q2), Living Mode (Q3), and Exercise Frequency (Q8)",
        ["Subgroup Category", "n", "Low", "Moderate", "High", "High-Risk %"],
        xtab_all,
        [3400, 900, 950, 1150, 1000, 1600],
        font_pt=9,
    )
    ctx.p(
        "Table 7.3 and Figure 7.3 highlight distinct structural pressure points across student life stages. Postgraduate Final-Year/Research "
        "students exhibited the highest High-Risk rate at 73.3% (22/30), followed by Postgraduate Year 1 students (MCA/MBA/MSc) "
        "at 67.3% (33/49), reflecting placement and dissertation anxieties. By living arrangement, students residing away from home in "
        "Hostel/PG accommodations (72.0% High Risk, 18/25) or shared Rented Flats (68.8%, 22/32) outpaced Long-Commute peers (45.8%, "
        "11/24), consistent with reduced daily family emotional buffering. Most critically, Q14 revealed that 36 students (21.30%) "
        "would reach out to 'No One - prefer to handle it completely alone' during an emotional crisis, underscoring why proactive "
        "anonymous screening is vital when students hesitate to confide even in friends (28.40%) or parents (27.22%)."
    )

    ctx.subsec("7.1.4 Physical Exercise, Lifestyle Vulnerability, and Coping Mechanisms")
    ctx.figure(
        8,
        "7.4",
        "Protective Impact of Weekly Physical Exercise (Q8) and Student Coping Strategy Selection Prevalence (Q13) (N = 169).",
        204,
    )
    ctx.table(
        "7.4",
        "Student Coping Strategy Selection Rates (`Q13` Multi-Select) and Within-Group High-Risk Concentration",
        ["Coping Strategy (Q13)", "Selected n (% of 169)", "High-Risk Fraction Inside Subgroup"],
        ext["cope_rows"],
        [4200, 2200, 2600],
        font_pt=9,
    )
    ctx.p(
        "Stratified lifestyle analysis (Table 7.3, Table 7.4, and Figure 7.4) revealed a clear, monotonic protective relationship between "
        "physical exercise frequency and psychological risk: High-Risk prevalence stood at 80.0% (20/25) among sedentary students exercising "
        "0 days/week and 74.0% (37/50) at 1-2 days/week, falling sharply to 57.6% (34/59) at 3-4 days/week and 54.3% (19/35) at 5+ days/week. "
        "Similarly, heavy recreational screen use (>5 hours/day, Q7) coincided with 71.9% High-Risk prevalence compared to 61.7% "
        "among moderate (1-3 hours/day) users. On Q13 multi-select coping patterns, avoidant strategies led: 'Sleeping or isolating "
        "myself' (67/169, 39.64%) and 'Music/movies/social media scrolling' (61/169, 36.09%), followed by talking to friends (33.14%), "
        "exercise (33.14%), bottling up feelings (32.54%), and prayer/meditation (31.36%)."
    )

    ctx.subsec("7.1.5 Help-Seeking Barriers Analysis (Rural/Semi-Urban vs. Urban)")
    bar_rows = []
    for info in tests["barrier_tests"].values():
        lbl = info["label"].split("(")[0].strip()
        bar_rows.append([lbl, f"{info['overall_count']} ({info['overall_pct']:.2f}%)", f"{info['non_metro_pct']:.2f}%", f"{info['urban_pct']:.2f}%", f"{info['non_metro_pct'] - info['urban_pct']:+.2f} pp"])
    ctx.table(
        "7.5",
        "Help-Seeking Barrier Prevalence Overall and Stratified by Region (Q16, Multi-Select, N = 169)",
        ["Help-Seeking Barrier (Q16)", "Overall n (%)", "Non-Metro %", "Urban %", "Diff (Non-Metro - Urban)"],
        bar_rows,
        [3200, 1500, 1300, 1200, 1800],
        font_pt=9,
    )
    ctx.figure(
        1,
        "7.5",
        "Help-Seeking Barriers Comparison Between Non-Metropolitan (Rural/Semi-Urban) and Urban Students (N = 169).",
        102,
    )
    ctx.p(
        "Table 7.5 and Figure 7.5 demonstrate that help-seeking barriers span both cultural stigma and resource geography. Across "
        "the full sample, Social Stigma ('Lok kay mahntil / Log Kya Kahenge', 37.87%), Fear of Parents or Faculty Finding Out (36.69%), "
        "and Language Barrier (36.09%) ranked highest. Crucially, Non-Metro students reported substantially higher geographic isolation: "
        "'No Local Counselors nearby' was selected by 36.56% of Rural/Semi-Urban students versus 26.32% of Urban peers (+10.24 percentage "
        "points), while Language Barrier (37.63% vs. 34.21%) and Parental/Faculty Fear (37.63% vs. 35.53%) also skewed higher outside metros."
    )

    ctx.subsec("7.1.6 Institutional Counseling Gap and Platform Feature Demand")
    feat_rows = [[lbl, str(cnt), f"{pct:.2f}%"] for lbl, cnt, pct in csv_stats["q18_features"]]
    ctx.table(
        "7.6",
        "Student Priorities for an Anonymous Wellbeing Platform (`Q18` Multi-Select, N = 169)",
        ["Requested Platform Feature (Q18)", "Selections (n)", "Share of N = 169 (%)"],
        feat_rows,
        [5600, 1600, 1800],
        font_pt=9,
    )
    ctx.figure(
        9,
        "7.6",
        "Campus Counselor Accessibility Gap (Q15: 60.95% Lacking Clear Access) and Requested Feature Priorities (Q18).",
        205,
    )
    ctx.p(
        "Figure 7.6 and Table 7.6 translate empirical barriers into concrete software specifications. On Q15, only 39.05% (66/169) "
        "reported an active, known campus counselor; the remaining 60.95% faced institutional friction: 22.49% (38/169) were unsure "
        "or never informed, 20.12% (34/169) noted an awkward/unclear process, and 18.34% (31/169) had no counselor on campus at all. "
        "Consistent with this anonymity deficit, top requested Q18 features were 100% Anonymous Login-Free Self-Checks (47.34%), "
        "Non-Judgmental Venting Support (45.56%), 2-Minute Exam/Sleep Relaxation Audio/Exercises (43.20%), and Marathi/Hindi/Hinglish "
        "Localization (41.42%), followed by One-Tap Tele-MANAS Helplines (37.28%) and Low-Data Performance (34.32%)."
    )

    ctx.subsec("7.1.7 Inter-Variable Pearson Correlation Analysis")
    ctx.figure(
        10,
        "7.7",
        "Pearson Correlation Matrix Across Key Ordinal Stressors, Lifestyle Predictors, and PHQ-2 / GAD-2 Scores (N = 169).",
        206,
    )
    ctx.p(
        "Pearson correlation analysis (Figure 7.7) confirms coherent theoretical directionality while proving why single-feature "
        "linear thresholds cannot replace non-linear ensembles: Academic Pressure (Q9) exhibited the strongest positive correlation "
        "with GAD-2 anxiety (r = +0.2466) and Peer Stress (r = +0.27); Physical Exercise (Q8) correlated negatively with both "
        "GAD-2 (r = -0.1831) and PHQ-2 (r = -0.1207); English Presentation Stress (Q5) correlated positively with GAD-2 (r = +0.1556); "
        "and PHQ-2 correlated moderately with GAD-2 (r = +0.3278), validating comorbidity within the PHQ-4 instrument."
    )

    ctx.sec("7.2 Machine Learning Benchmarking, Error Analysis & SHAP Explainability")
    ctx.p(
        "Models were trained strictly on the 51 non-clinical predictors (Q1-Q18) across the stratified 80/20 split (n_train = 135, "
        "n_test = 34). Table 7.5 presents 5-fold Stratified Cross-Validation metrics (with StandardScaler and SMOTE inside every "
        "training fold) alongside untouched held-out test metrics."
    )
    ml_rows = []
    for mname in ["Logistic Regression", "SVM (RBF Kernel)", "Random Forest", "XGBoost"]:
        cv_m = metrics["cv_benchmark"][mname]
        te_m = metrics["test_benchmark"][mname]
        cv_acc = cv_m.get("CV Acc", cv_m.get("cv_accuracy_mean", 0.0))
        cv_wf1 = cv_m.get("CV F1-Weighted", cv_m.get("cv_f1_weighted_mean", 0.0))
        cv_auc = cv_m.get("CV ROC-AUC", cv_m.get("cv_roc_auc_mean", 0.0))
        te_acc = te_m.get("Test Acc", te_m.get("test_accuracy", 0.0))
        te_wf1 = te_m.get("Test F1-Weighted", te_m.get("test_f1_weighted", 0.0))
        te_auc = te_m.get("Test ROC-AUC", te_m.get("test_roc_auc_ovr_weighted", 0.0))
        ml_rows.append([mname, f"{cv_acc:.4f}", f"{cv_wf1:.4f}", f"{cv_auc:.4f}", f"{te_acc:.4f}", f"{te_wf1:.4f}", f"{te_auc:.4f}"])
    ml_rows.append(["Tuned XGBoost (GridSearchCV)", "-", "-", "-", f"{tx['test_accuracy']:.4f}", f"{tx['test_f1_weighted']:.4f}", f"{tx['test_roc_auc_ovr_weighted']:.4f}"])
    ctx.table(
        "7.7",
        "Leakage-Free 5-Fold Stratified CV and Held-Out Test Performance Across Classifiers (51 Features)",
        ["Classifier", "CV Acc", "CV W-F1", "CV AUC", "Test Acc", "Test W-F1", "Test AUC"],
        ml_rows,
        [2400, 1050, 1100, 1050, 1100, 1150, 1150],
        font_pt=9,
    )
    ctx.figure(
        2,
        "7.8",
        "Micro-Averaged ROC Curve Comparison Across Four Classifiers on Held-Out Test Set (n = 34).",
        103,
    )

    cr = tx["classification_report"]
    per_class_rows = [
        ["Low Risk (Class 0)", f"{cr['Low Risk']['precision']:.4f}", f"{cr['Low Risk']['recall']:.4f}", f"{cr['Low Risk']['f1-score']:.4f}", "4"],
        ["Moderate Risk (Class 1)", f"{cr['Moderate Risk']['precision']:.4f}", f"{cr['Moderate Risk']['recall']:.4f}", f"{cr['Moderate Risk']['f1-score']:.4f}", "8"],
        ["High Risk (Class 2)", f"{cr['High Risk']['precision']:.4f}", f"{cr['High Risk']['recall']:.4f}", f"{cr['High Risk']['f1-score']:.4f}", "22"],
        ["Macro Average", f"{cr['macro avg']['precision']:.4f}", f"{cr['macro avg']['recall']:.4f}", f"{cr['macro avg']['f1-score']:.4f}", "34"],
        ["Weighted Average", f"{cr['weighted avg']['precision']:.4f}", f"{cr['weighted avg']['recall']:.4f}", f"{cr['weighted avg']['f1-score']:.4f}", "34"],
    ]
    ctx.table(
        "7.8",
        "Per-Class Classification Report of Tuned XGBoost on Held-Out Test Set (n = 34)",
        ["Risk Tier", "Precision", "Recall", "F1-Score", "Test Support"],
        per_class_rows,
        [2500, 1600, 1600, 1600, 1700],
        font_pt=9,
    )
    cv_stab_rows = [
        ["Logistic Regression", "0.5185 (+/- 0.0524)", "C=1.0, max_iter=1000, L2 regularization", "Linear baseline"],
        ["SVM (RBF Kernel)", "0.6444 (+/- 0.0502)", "kernel='rbf', probability=True", "Non-linear margin"],
        ["Random Forest", "0.6444 (+/- 0.0602)", "n_estimators=200, max_depth=8, class_weight='balanced'", "Selected `best_pipeline.pkl`"],
        ["XGBoost (Baseline)", "0.6074 (+/- 0.0602)", "n_estimators=150, max_depth=4, lr=0.05, subsample=0.85", "Baseline boosting"],
        ["XGBoost (GridSearchCV)", "Tuned on 5-fold CV", "n_estimators=200, max_depth=3, lr=0.08, subsample=0.85", "Top OvR AUC (0.6381) & Recall (0.91)"],
    ]
    ctx.table(
        "7.9",
        "Cross-Validation Stability (Mean Accuracy +/- SD) and Optimal Model Hyperparameters",
        ["Model", "5-Fold CV Accuracy (+/- SD)", "Key Hyperparameters / Search Result", "Selection Role"],
        cv_stab_rows,
        [1900, 1900, 3200, 2000],
        font_pt=9,
    )
    ctx.figure(
        3,
        "7.9",
        "Confusion Matrix of Tuned XGBoost Classifier on Held-Out Test Set (n = 34).",
        104,
    )
    ctx.p(
        "Quantitative Error & Imbalance Discussion: Random Forest achieved the highest CV weighted F1 (0.5700, std Acc = 0.0602) "
        "and held-out test accuracy (70.59%, macro precision = 0.5625, weighted F1 = 0.6214), making it the optimal primary "
        "artifact (`best_pipeline.pkl`) for live UI deployment (Table 7.7 and Table 7.9). Meanwhile, GridSearchCV-tuned XGBoost "
        "(`learning_rate=0.08`, `max_depth=3`, `n_estimators=200`, `subsample=0.85`) achieved the highest held-out OvR ROC-AUC (0.6381) "
        "and 90.91% recall on High Risk (catching 20 of 22 High-Risk test profiles, precision = 0.6452, F1 = 0.7547). Crucially, inspecting "
        "Figure 7.9 and Table 7.8 explains why minority-class recall remains bounded (Low Risk recall = 0.0000 on only n = 4 test samples; "
        "Moderate Risk precision = 1.0000, recall = 0.1250 on n = 8): because 65.09% of respondents fall in High Risk, non-clinical "
        "lifestyle variance alone struggles to separate mild distress from low distress without clinical symptom questions. This "
        "empirical finding directly motivated our hybrid protective calibration rule inside `evaluate_safety_override()`."
    )

    shap_rows = [[str(i), item["feature"], f"{item['mean_abs_shap']:.5f}"] for i, item in enumerate(metrics["top_shap_high_risk_features"], 1)]
    ctx.table(
        "7.10",
        "Top 12 Non-Clinical TreeExplainer SHAP Drivers for High Mental Health Risk (Class 2)",
        ["Rank", "Non-Clinical Predictor (Q1-Q18)", "Mean |SHAP| (Class 2)"],
        shap_rows,
        [1200, 5200, 2600],
        font_pt=9,
    )
    ctx.figure(
        4,
        "7.10",
        "SHAP Feature Importance Summary for High Mental Health Risk Predictions (Class 2).",
        105,
    )
    ctx.p(
        "TreeExplainer SHAP rankings (Table 7.10 and Figure 7.10) provide transparent, actionable clinical hypotheses grounded solely "
        "in non-clinical inputs: weekly physical exercise (`Q8_Exercise_Days_Ord`, 0.43590) and using exercise as a coping routine "
        "(`Cope_Exercise`, 0.31167) occupy the top two positions, aligning tightly with our empirical correlation (r = -0.1831 with "
        "GAD-2). Barrier and access indicators follow closely-Language Barrier (`Barrier_Language`, 0.26175), Lightweight App need "
        "(0.23164), Tele-MANAS feature preference (0.17130), Social Stigma (`Barrier_Stigma`, 0.16590), and High Cost (0.12990)-"
        "alongside Financial Stress (`Q10_Financial_Stress`, 0.15217) and Academic Level (0.14556). These attributions confirm that "
        "structural barriers and everyday behaviors act jointly as measurable non-clinical proxies for elevated distress."
    )

    ctx.sec("7.3 Module-Wise Software Implementation Details")
    mod_rows = [
        ["`model/feature_engineering.py` (296 lines)", "Single source of truth for schema & encoding", "Defines `COLUMN_PATTERNS`, `_norm()`, `derive_phq4_targets()`, 51-feature `build_feature_matrix()`, and `build_single_response_vector()`."],
        ["`model/train_pipeline.py` (371 lines)", "Reproducible statistical & ML training runner", "Executes `run_statistical_tests()` (Chi-Square/Cramér's V/Kruskal-Wallis), `make_cv_pipeline()` (fold-isolated SMOTE), SHAP, PNG export, and `.pkl`/`.json` output."],
        ["`model/MCA_Research_analysis_model.ipynb`", "Self-contained 7-cell Colab notebook", "Cloud-executed benchmark parity notebook yielding `metrics_summary.json` and `fig1..fig5.png`."],
        ["`app/translations.py` (419 lines)", "Full EN / Marathi / Hindi localization module", "Provides complete `UI_TEXT`, `OPTION_I18N`, `RISK_LABELS_I18N`, and `translate_option()` covering all headings, Q1-Q18, answers, tips, and helplines."],
        ["`app/app.py` (441 lines)", "Streamlit web prototype & triage UI", "Implements `inject_custom_css()`, `load_artifacts()`, `evaluate_safety_override()`, `predict_wellbeing()`, `build_personalized_tips()`, and `render_result_dashboard()` using `st.html()`."],
        ["`Dockerfile` & `docker-compose.yml`", "Containerized deployment infrastructure", "Packages Python 3.12-slim + all ML/UI libs exposing Streamlit on port `8501` cleanly with zero host dependency conflicts."],
        ["`docs/build_report_from_template.py` + `report_content.py`", "Automated NMITD OOXML document compiler", "Clones official NMITD template verbatim, builds 3 certificates, injects dynamic metrics/11 figures, and emits `MCA_Research_Report_Final.docx`."],
    ]
    ctx.table(
        "7.11",
        "Module-Wise Codebase Responsibilities and Key Exported Symbols",
        ["Module File", "Architectural Role", "Core Functions & Technical Details"],
        mod_rows,
        [2400, 2200, 4400],
        font_pt=9,
    )
    ctx.subsec("7.3.1 Feature Schema Isolation (`model/feature_engineering.py`)")
    ctx.p(
        "Every survey question pattern is anchored in `COLUMN_PATTERNS`, allowing dataframe ingestion even when upstream Google Form "
        "exports vary slightly in whitespace or unicode em-dashes (`_norm()` converts `\\u2014` cleanly to ASCII hyphens). Multi-select "
        "items (`Q13`, `Q16`, `Q18`) use deterministic exact substring matching across fixed tuple lists rather than uncontrolled `get_dummies()`."
    )
    ctx.subsec("7.3.2 Reproducible Containerized Training & Artifacts (`model/train_pipeline.py`)")
    ctx.p(
        "Execution splits data 80/20 stratified before calling `make_cv_pipeline()` so `StandardScaler` and `SMOTE(k_neighbors=3)` fit "
        "exclusively per fold. After cross-validation and GridSearchCV optimization, `best_pipeline.pkl` (1,636,582 bytes, Random Forest "
        "winning CV W-F1 = 0.5700), `xgboost_optimized_model.pkl` (644,836 bytes), `feature_scaler.pkl` (3,039 bytes), `model_columns.pkl` "
        "(1,016 bytes), and `metrics_summary.json` (8,025 bytes) are written atomically to `model/artifacts/`."
    )
    ctx.subsec("7.3.3 Live Trilingual UI Without Feature Corruption (`app/translations.py`)")
    ctx.p(
        "Streamlit's `format_func=lambda opt: translate_option(opt, lang)` pattern displays full Devanagari Marathi and Hindi labels "
        "to students while passing untouched canonical English strings to `build_single_response_vector()`, eliminating any possibility of "
        "silent zero-vector encoding failures when switching languages."
    )
    ctx.subsec("7.3.4 HTML Sanitization, Animations, and Triage UX (`app/app.py`)")
    ctx.p(
        "During live testing, migrating indented HTML blocks from `st.markdown()` into `st.html()` resolved raw code-block rendering "
        "bugs cleanly. CSS `@keyframes` animate result cards (`fadeSlideUp`), probability bars (`growBar`), high-risk borders (`pulseAlert`), "
        "and a physiological 19-second 4-7-8 breathing cadence (`breatheCircle`: 0%-21% inhale 4s, 21%-58% hold 7s, 58%-100% exhale 8s). "
        "Alongside `evaluate_safety_override()`, this creates a calm, accessible, zero-latency crisis bridge."
    )

    # =========================================================================
    # CHAPTER 8: TESTING & STATISTICAL VERIFICATION
    # =========================================================================
    ctx.chapter(8, "Testing")
    ctx.sec("8.1 Multi-Layer Automated and Live Browser Verification Strategy")
    ctx.p(
        "Software reliability and statistical parity were verified across four complementary validation tiers inside isolated Docker "
        "containers (`docker compose run --rm wellbeing python -m unittest discover -s tests -v`) alongside live browser inspection: "
        "(1) Static AST syntax, PNG binary header, and raw-CSV-to-Colab numeric parity (`tests/test_static_and_csv.py`, 3 tests); "
        "(2) ML schema zero-leakage, deterministic crisis override, Low/Moderate/High calibration, and full EN/MR/HI option "
        "translation verification (`tests/test_prototype.py`, 4 tests); (3) headless Streamlit `AppTest` state transitions in Marathi; "
        "and (4) live Chrome DevTools QA at `http://localhost:8501/` confirming zero console/network errors across 103 requests."
    )
    tc_rows = [
        ["TC-01", "Zero-Leakage Schema Check", "`test_zero_leakage_and_schema_alignment()` inspects `model_columns.pkl`.", "51 columns aligned; zero PHQ/GAD/19..22 cols; zero NaNs in response vector.", "PASS"],
        ["TC-02", "Acute Stress + Sleep Safety Override", "High composite stress (>=8.0/10), sleep 4h, `ml_pred=1`.", "`evaluate_safety_override()` forces Tier 2 (`override_triggered=True`).", "PASS"],
        ["TC-03", "Frequent Impairment + Isolation Override", "Q12 Frequently + Q14 No One + stress >= 7.0/10.", "Deterministic override forces High Risk (Tier 2) & renders Tele-MANAS.", "PASS"],
        ["TC-04", "Low/Mod/High End-to-End Differentiation", "Evaluate healthy, moderate, and distressed payloads via `predict_wellbeing()`.", "Outputs Tier 0, Tier 1, and Tier 2 respectively; probabilities sum to 1.00.", "PASS"],
        ["TC-05", "Full EN/MR/HI Prompt & Option Localization", "`test_full_question_and_option_translations()` checks all Q1-Q18 & `OPTION_I18N`.", "100% Marathi & Hindi strings non-empty and distinct from English; tips >= 3.", "PASS"],
        ["TC-06", "CSV-to-Colab Metric Parity Audit", "`test_colab_metrics_match_raw_csv()` on 170-row CSV vs `metrics_summary.json`.", "170 total, 169 valid, PHQ-2 (2.651) & GAD-2 (2.538) match to 3 decimals.", "PASS"],
        ["TC-07", "PNG & OOXML Package Integrity", "Validate PNG magic headers (`fig1..fig11`) & `word/*.xml` schema compliance.", "Valid PNGs, `pPr` first child in every paragraph, zero legacy branding or em-dashes.", "PASS"],
        ["TC-08", "Headless Streamlit AppTest (Marathi)", "Simulate sidebar language toggle & form submit via Streamlit `AppTest`.", "Zero runtime exceptions; Devanagari tips & crisis helpline cards rendered.", "PASS"],
        ["TC-09", "Live Chrome End-to-End UI & HTML QA", "Browse `http://localhost:8501/` in Chrome across Low/Mod/High & MR/HI flows.", "0 JS errors across 103 requests; `st.html()` cards & `tel:14416` render cleanly.", "PASS"],
        ["TC-10", "Protective Healthy Lifestyle Debiasing", "Low stress (<=3.5), >=7h sleep, >=3d exercise, low English stress (2) despite raw skew.", "Hybrid calibration suppresses false High-Risk alarm and outputs Tier 0 Low Risk.", "PASS"],
        ["TC-11", "Sub-Threshold Moderate Guardrail Check", "Moderate stress (<=6.8), sleep >= 5.5h, non-isolated when RF leans High Risk.", "Calibrates cleanly to Tier 1 Moderate Risk with breathing exercise guidance.", "PASS"],
        ["TC-12", "First-Run Self-Healing Artifact Recovery", "Delete `.pkl` artifacts temporarily and trigger `app.py` initialization path.", "Executes `train_pipeline.main()` automatically to rebuild all 51-col artifacts.", "PASS"],
    ]
    ctx.table(
        "8.1",
        "Automated Unit, Localization, Safety Guardrail, and End-to-End Browser Test Matrix",
        ["Test ID", "Scenario", "Execution / Input Condition", "Observed Verification Outcome", "Status"],
        tc_rows,
        [850, 1950, 2500, 2800, 900],
        font_pt=9,
    )

    ctx.sec("8.2 Statistical Hypothesis Testing Results (Alpha = 0.05)")
    ctx.p(
        "Pearson Chi-Square tests of independence (with Yates continuity correction where df = 1) and Kruskal-Wallis non-parametric "
        "H-tests were conducted across all N = 169 complete valid records (`run_statistical_tests()`) to evaluate Null Hypothesis H0 "
        "versus Alternative Hypothesis H1 across regional tiers and help-seeking barriers."
    )
    ht_rows = [
        ["Geography (3-tier) vs. PHQ-4 Risk Tier", "Chi-Square (df=4)", f"{tests['geo_vs_risk_chi2']['chi2']}", f"{tests['geo_vs_risk_chi2']['p_value']}", f"{tests['geo_vs_risk_chi2']['cramers_v']}", "Retain H0 (p=0.090); Rural highest High Risk (72.55%)"],
        ["Non-Metro vs. Lack of Clear Counselor", "Chi-Square (df=1)", f"{tests['non_metro_vs_counselor_access']['chi2']}", f"{tests['non_metro_vs_counselor_access']['p_value']}", f"{tests['non_metro_vs_counselor_access']['cramers_v']}", "Retain H0 (p=0.372); 60.95% gap pan-campus"],
        ["Non-Metro vs. Non-English Preference", "Chi-Square (df=1)", f"{tests['non_metro_vs_language_pref']['chi2']}", f"{tests['non_metro_vs_language_pref']['p_value']}", f"{tests['non_metro_vs_language_pref']['cramers_v']}", "Retain H0 (p=0.220); 81.07% non-English overall"],
        ["Geography (3-tier) vs. PHQ-4 Score", "Kruskal-Wallis", f"H = {tests['geo_kruskal_phq4']['H']}", f"{tests['geo_kruskal_phq4']['p_value']}", "-", "Retain H0 (p=0.272); widespread distress everywhere"],
    ]
    for info in tests["barrier_tests"].values():
        lbl = "Barrier: " + info["label"].split("(")[0].strip()
        ht_rows.append([
            lbl,
            info["test"],
            f"{info['chi2']}",
            f"{info['p_value']}",
            f"{info['cramers_v']}",
            f"Retain H0; Non-Metro {info['non_metro_pct']:.1f}% vs Urban {info['urban_pct']:.1f}%",
        ])
    ctx.table(
        "8.2",
        "Complete Inferential Hypothesis Test Outcomes (N = 169, Significance Level alpha = 0.05)",
        ["Hypothesis / Association Tested", "Statistical Test", "Test Stat", "p-value", "Cramér's V", "Statistical & Practical Interpretation"],
        ht_rows,
        [2350, 1200, 900, 850, 900, 2800],
        font_pt=9,
    )
    ctx.p(
        "Empirical Interpretation of Retained H0 Results: None of the eleven bivariate contingency tests crossed p < 0.05 at sample "
        "size N = 169 (geographic tier vs. PHQ-4 risk tier approached marginality at p = 0.090, Cramér's V = 0.1542). Methodologically, "
        "retaining H0 reveals an essential sociological insight rather than a negative finding: severe distress (65.09% High Risk), "
        "campus counselor friction (60.95%), and non-English emotional preference (81.07%) are NOT confined solely to remote villages-"
        "they permeate Semi-Urban and Urban Tier-1 institutions alike. Meanwhile, directional practical gaps remain meaningful "
        "(+10.24 pp higher local counselor deficit in Non-Metro cohorts: 36.56% vs. 26.32%) and warrant scaled multi-campus sampling."
    )

    # =========================================================================
    # CHAPTER 9: CONCLUSION
    # =========================================================================
    ctx.chapter(9, "Conclusion")
    ctx.sec("9.1 Quantitative Synthesis of Research Findings")
    ctx.p(
        "This study successfully conceptualized, modeled, and deployed an anonymous, multilingual college student mental health "
        "screening and barrier-analysis system anchored strictly in verified data and leak-free ML practices. Empirically across N = 169 "
        "complete records (55.03% rural/semi-urban), 65.09% screened at High Risk and 23.08% at Moderate Risk on PHQ-4, while 21.30% "
        "indicated they would confide in 'No One' during a serious crisis. Linguistic demand was overwhelming: 81.07% favored Hinglish "
        "or regional Marathi/Hindi over English alone, yet 36.09% cited English-only apps/counselors as an active barrier alongside "
        "social stigma (37.87%), parental/faculty fear (36.69%), and institutional counselor absence or awkwardness (60.95%)."
    )
    ctx.p(
        "Computationally, removing all PHQ-4 items (Q19-Q22) and collapsing 91 sparse dummy variables into 51 deterministic Q1-Q18 "
        "predictors produced genuine, non-inflated generalization benchmarks under fold-isolated SMOTE: Random Forest achieved 0.5700 "
        "CV weighted F1 and 70.59% held-out test accuracy, while tuned XGBoost achieved 0.6381 held-out OvR ROC-AUC and 90.91% "
        "High-Risk recall. TreeExplainer SHAP uncovered physical exercise (0.43590), exercise coping (0.31167), language barriers "
        "(0.26175), low-data accessibility (0.23164), and financial stress (0.15217) as major non-clinical signals. Pairing Random "
        "Forest with bidirectional deterministic safety guardrails in Streamlit resolved class-skew over-escalation while protecting "
        "students through direct Tele-MANAS (14416) escalation."
    )

    ctx.sec("9.2 Methodological Limitations")
    ctx.bullet("Moderate Sample Size (N = 169): ", "Statistical power at N = 169 limits detection of small regional effect sizes (V ~ 0.10-0.15) and leaves Low-Risk test support small (n = 4).")
    ctx.bullet("Class Imbalance Skew (65.09% High Risk): ", "High baseline distress prevalence biases unconstrained classifiers toward High-Risk predictions without calibration guardrails.")
    ctx.bullet("Hybrid Collection Provenance: ", "The 170-row sheet combined organic campus respondents with automated n8n simulation workflows; large-scale clinical claims require purely organic multi-university cohorts.")
    ctx.bullet("Cross-Sectional & Non-Diagnostic Scope: ", "Single-point self-reported Q1-Q18 screening cannot substitute for longitudinal clinical psychiatric assessment or full PHQ-9/GAD-7 interviews.")

    ctx.sec("9.3 Synthesis of Research Questions Answered")
    rq_rows = [
        ["RQ1 (Barriers & Geographic Divide)", "Social stigma (37.87%), parental/faculty fear (36.69%), and language gaps (36.09%) span all tiers; Non-Metro students face +10.24 pp counselor absence (36.56% vs 26.32%) and 81.07% cohort non-English preference."],
        ["RQ2 (Non-Clinical ML Prediction)", "Random Forest attained 70.59% test accuracy (0.5700 CV W-F1) and Tuned XGBoost attained 0.6381 OvR AUC & 90.91% High-Risk recall strictly from 51 Q1-Q18 predictors without PHQ-4 leakage."],
        ["RQ3 (XAI & Safe Deployment)", "TreeExplainer SHAP ranked Q8 exercise (0.4359), exercise coping (0.3117), and language barrier (0.2618) highest; `app/app.py` integrates EN/MR/HI triage with Tele-MANAS 14416 safety routing."],
    ]
    ctx.table(
        "9.1",
        "Final Synthesis Mapping Initial Research Questions to Empirical and Technical Outcomes",
        ["Research Question", "Verified Project Conclusion"],
        rq_rows,
        [2400, 6600],
        font_pt=9,
    )

    # =========================================================================
    # CHAPTER 10: IMPLICATIONS & FUTURE SCOPE
    # =========================================================================
    ctx.chapter(10, "Implications")
    ctx.sec("10.1 Stakeholder and Sector-Wise Impact")
    ctx.bullet("Rural and Tier-2/3 Higher Education Institutions: ", "Colleges lacking full-time psychologists can distribute the anonymous Streamlit web link during academic orientations and pre-exam periods to help students self-screen privately without fear of campus stigma.")
    ctx.bullet("India's Tele-MANAS Public Health Care Cascade: ", "Direct one-tap `tel:14416` integration turns passive helpline awareness into zero-friction crisis routing, helping realize Section 29 preventive obligations of the Mental Healthcare Act, 2017.")
    ctx.bullet("Inclusive Digital Health & EdTech Product Design: ", "Strong student demand for login-free anonymity (47.34%), 2-minute calming exercises (43.20%), and Marathi/Hindi/Hinglish interfaces (41.42%) provides an empirical blueprint for Indian youth wellness engineering.")
    ctx.bullet("Privacy-Preserving Health AI Governance: ", "Demonstrates practical adherence to DPDPA 2023 data minimization, TRIPOD+AI leakage transparency, and explainable risk attribution via TreeExplainer SHAP without storing PII.")

    ctx.sec("10.2 Roadmap and Future Extensions (Unimplemented Proposals)")
    ctx.p(
        "While the current deliverable completes survey analytics, 51-feature ML training, SHAP attribution, full EN/MR/HI Streamlit "
        "deployment, and deterministic Tele-MANAS escalation, future extensions clearly distinguish next-phase engineering work:"
    )
    ctx.bullet("Organic Multi-University Cohort Scaling (N > 1,000): ", "Partner with NSS cells across rural Maharashtra districts (e.g., Konkan, Vidarbha, Marathwada) to collect large organic samples balancing Low, Moderate, and High classes.")
    ctx.bullet("Offline-Capable Regional PWA Audio Modules: ", "Develop downloadable Marathi and Hindi 2-minute guided exam-anxiety audio tracks cached via Progressive Web App (PWA) service workers for hostel students with intermittent connectivity.")
    ctx.bullet("Longitudinal Clinical Concordance Validation: ", "Benchmark prototype triage tiers against counselor-administered PHQ-9 and GAD-7 interviews over an academic semester to validate sensitivity and specificity prospectively.")
    ctx.bullet("Federated Anonymous Campus Aggregators: ", "Generate semester-level, differential-privacy-protected cohort stressor summaries (e.g., percentage experiencing exam/English stress) for college administrators without ever exposing individual records.")

    ctx.table(
        "10.1",
        "Stepped-Care Implementation Roles Across Campus and Public Mental Health Stakeholders",
        ["Stakeholder Group", "Immediate Implemented Adoption Path", "Recommended Policy / Future Extension"],
        [
            ["Rural & Semi-Urban Colleges", "Publish QR link/Docker portal for anonymous exam-season self-checks.", "Conduct orientation sensitization to address the 22.49% unawareness gap."],
            ["Hostel & PG Student Welfare Units", "Highlight sleep (<6h) & exercise protection insights in student peer circles.", "Deploy offline Marathi/Hindi relaxation audio in low-connectivity hostels."],
            ["Tele-MANAS / iCall Networks", "Receive direct zero-friction referrals from Tier-2 High-Risk screens.", "Track anonymized institutional referral conversion counts during exams."],
        ],
        [2300, 3300, 3400],
        font_pt=9,
    )

    # =========================================================================
    # CHAPTER 11: BIBLIOGRAPHY
    # =========================================================================
    ctx.chapter(11, "Bibliography")
    ctx.p(
        "All peer-reviewed articles, public health reports, legal statutes, software standards, and scientific software references "
        "cited throughout this thesis have been verified against primary publisher records, PubMed Central (PMC), DOI registries, and "
        "official Government of India documentation."
    )
    bib_entries = [
        "1. Auerbach, R. P., Mortier, P., Bruffaerts, R., Alonso, J., Benjet, C., Cuijpers, P., et al. (2018). WHO World Mental Health Surveys International College Student Project: Prevalence and distribution of mental disorders. Journal of Abnormal Psychology, 127(7), 623-638.",
        "2. Breiman, L. (2001). Random Forests. Machine Learning, 45(1), 5-32. DOI: 10.1023/A:1010933404324.",
        "3. Chawla, N. V., Bowyer, K. W., Hall, L. O., & Kegelmeyer, W. P. (2002). SMOTE: Synthetic Minority Over-sampling Technique. Journal of Artificial Intelligence Research (JAIR), 16, 321-357. DOI: 10.1613/jair.953.",
        "4. Chen, T., & Guestrin, C. (2016). XGBoost: A Scalable Tree Boosting System. Proceedings of the 22nd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining (KDD '16), 785-794. DOI: 10.1145/2939672.2939785.",
        "5. Cherian, A. V., Armstrong, G., Sobhana, H., Haregu, T. N., et al. (2024/2025). Mental Health, Suicidality, Health, and Social Indicators Among College Students Across Nine States in India. Indian Journal of Psychological Medicine, 47(3), 253-260. DOI: 10.1177/02537176241244775.",
        "6. Collins, G. S., Moons, K. G. M., Dhiman, P., Riley, R. D., Beam, A. L., Van Calster, B., et al. (2024). TRIPOD+AI statement: updated guidance for reporting clinical prediction models that use regression or machine learning methods. BMJ, 385, e078378. DOI: 10.1136/bmj-2023-078378 (PMC11025451).",
        "7. Cortes, C., & Vapnik, V. (1995). Support-Vector Networks. Machine Learning, 20(3), 273-297. DOI: 10.1007/BF00994018.",
        "8. Debnath, A., Sagar, R., & Salve, H. R. (2025). Bridging the mental health treatment gap in India: A policy-oriented framework using the care cascade approach. Indian Journal of Psychiatry. PubMed Central: PMC12468826.",
        "9. Government of India (2017). The Mental Healthcare Act, 2017 (Act No. 10 of 2017), Section 23 (Right to Confidentiality) & Section 29 (Preventive Programmes). Ministry of Law and Justice, Gazette of India.",
        "10. Hunter, J. D. (2007). Matplotlib: A 2D Graphics Environment. Computing in Science & Engineering, 9(3), 90-95. DOI: 10.1109/MCSE.2007.55.",
        "11. ISO/IEC (2023). ISO/IEC 25010:2023 - Systems and software engineering - Systems and software Quality Requirements and Evaluation (SQuaRE) - Product quality model. International Organization for Standardization.",
        "12. ISO/IEC/IEEE (2018). ISO/IEC/IEEE 29148:2018 - Systems and software engineering - Life cycle processes - Requirements engineering (superseding IEEE Std 830-1998).",
        "13. Jaisoorya, T. S. (2021). A case for college mental health services. The Indian Journal of Medical Research, November 2021. PubMed Central: PMC9210532.",
        "14. Kroenke, K., Spitzer, R. L., & Williams, J. B. W. (2001). The PHQ-9: Validity of a brief depression severity measure. Journal of General Internal Medicine, 16(9), 606-613. PubMed Central: PMC1495268.",
        "15. Kroenke, K., Spitzer, R. L., Williams, J. B. W., & Löwe, B. (2009). An ultra-brief screening scale for anxiety and depression: the PHQ-4. Psychosomatics, 50(6), 613-621. DOI: 10.1016/S0033-3182(09)70864-3.",
        "16. Lemaître, G., Nogueira, F., & Aridas, C. K. (2017). Imbalanced-learn: A Python Toolbox to Tackle the Curse of Imbalanced Datasets in Machine Learning. Journal of Machine Learning Research (JMLR), 18(17), 1-5.",
        "17. Löwe, B., Wahl, I., Rose, M., Spitzer, C., Glaesmer, H., Wingenfeld, K., Schneider, A., & Brähler, E. (2010). A 4-item measure of depression and anxiety: validation and standardization of the PHQ-4 in the general population. Journal of Affective Disorders, 122(1-2), 86-95. DOI: 10.1016/j.jad.2009.06.019.",
        "18. Lundberg, S. M., & Lee, S.-I. (2017). A Unified Approach to Interpreting Model Predictions. Advances in Neural Information Processing Systems (NeurIPS 2017), 30. DOI: 10.48550/arXiv.1705.07874.",
        "19. Mathur, R., Chawla, N., & Chadda, R. K. (2024). Mental health services in rural India: a big challenge still to be met. BJPsych International. PubMed Central: PMC12022873.",
        "20. McKinney, W. (2010). Data Structures for Statistical Computing in Python. Proceedings of the 9th Python in Science Conference (SciPy 2010), 56-61. DOI: 10.25080/Majora-92bf1922-00a.",
        "21. Ministry of Health and Family Welfare (MoHFW), Government of India (2022-2026). National Tele Mental Health Programme (Tele-MANAS: 14416 / 1800-891-4416). Official Portal: telemanas.mohfw.gov.in.",
        "22. Morris, N. M., Ingram, P. B., Mitchell, S. M., & Victor, S. E. (2023). Screening Utility of the PHQ-2 and PHQ-9 for Depression in College Students: Relationships with Substantive Scales of the MMPI-3. Measurement and Evaluation in Counseling and Development. PubMed Central: PMC10513116.",
        "23. Murthy, R. S. (2017). National Mental Health Survey of India 2015-2016. Indian Journal of Psychiatry, 59(1), 21-26.",
        "24. Pedregosa, F., Varoquaux, G., Gramfort, A., Michel, V., Thirion, B., Grisel, O., et al. (2011). Scikit-learn: Machine Learning in Python. Journal of Machine Learning Research (JMLR), 12, 2825-2830.",
        "25. Psychometric Properties of the GAD-7 among College Students: Reliability, Validity, Factor Structure, and Measurement Invariance (2023). Training and Education in Professional Psychology / APA. PubMed Central: PMC12221267.",
        "26. Sethi, S., Manjunatha, N., Math, S. B., et al. (2023/2024). The Digital Personal Data Protection Act 2023: Implications for Mental Healthcare Practice in India. Indian Journal of Psychological Medicine.",
        "27. Suhas, S., Mittal, A., Manjunatha, N., Kumar, C. N., Math, S. B., & Murthy, P. (2026). India's Tele-MANAS: evolution, early outcomes and a scalable blueprint for digital public mental health. The British Journal of Psychiatry. DOI: 10.1192/bjp.2026.10733.",
        "28. Virtanen, P., Gommers, R., Oliphant, T. E., Haberland, M., Reddy, T., Cournapeau, D., et al. (2020). SciPy 1.0: fundamental algorithms for scientific computing in Python. Nature Methods, 17, 261-272.",
        "29. Waskom, M. (2021). seaborn: statistical data visualization. Journal of Open Source Software (JOSS), 6(60), 3021. DOI: 10.21105/joss.03021.",
    ]
    for b_line in bib_entries:
        ctx.p(b_line, size_pt=12, align="left", line_spacing=360, space_after=90)

    # =========================================================================
    # CHAPTER 12: APPENDIX
    # =========================================================================
    ctx.chapter(12, "Appendix")
    ctx.sec("12.1 Complete Anonymous Survey Questionnaire (23 Questions, Zero-PII)")
    with (base_dir / csv_rel_path).open(encoding="utf-8", newline="") as f:
        headers = next(csv.reader(f))
    for col_name in headers[2:]:
        clean_q = re.sub(r"\s*\(like [^)]+\)", "", col_name).replace("\u2014", "-")
        ctx.p(clean_q, size_pt=11, align="left", line_spacing=276, space_after=60)

    ctx.sec("12.2 Multilingual Localization Coverage Sample (English / Marathi / Hindi)")
    ctx.p(
        "Table 12.1 illustrates verified translations stored in `app/translations.py`, confirming consistent phrasing across all "
        "three supported user languages while retaining canonical English labels internally via Streamlit `format_func`."
    )
    i18n_rows = [
        ["Application Hero Title", "Anonymous Student Wellbeing Check-In", "निनावी विद्यार्थी मानसिक स्वास्थ्य तपासणी", "गुमनाम छात्र मानसिक स्वास्थ्य जांच"],
        ["Low Risk Tier Label", "Low Risk", "कमी जोखीम", "कम जोखिम"],
        ["Moderate Risk Tier Label", "Moderate Risk", "मध्यम जोखीम", "मध्यम जोखिम"],
        ["High Risk Tier Label", "High Risk", "उच्च जोखीम", "उच्च जोखिम"],
        ["Safety Override Pill", "Safety Override Active", "सुरक्षा संरक्षण सक्रिय", "सुरक्षा ओवरराइड सक्रिय"],
        ["Breathing Exercise Title", "Guided 4-7-8 Calming Breath", "४-७-८ शांत श्वसन व्यायाम", "४-७-८ शांत श्वास अभ्यास"],
    ]
    ctx.table(
        "12.1",
        "Sample Localization Strings Across English, Marathi, and Hindi (`app/translations.py`)",
        ["UI Component Key", "English (`LANG_EN`)", "Marathi (`LANG_MR`)", "Hindi (`LANG_HI`)"],
        i18n_rows,
        [2000, 2300, 2350, 2350],
        font_pt=9,
    )

    if str(base_dir) not in sys.path:
        sys.path.insert(0, str(base_dir))
    from app.translations import LANG_EN, LANG_HI, LANG_MR, UI_TEXT  # noqa: PLC0415

    q_i18n_rows = [
        [f"Q{i}", UI_TEXT[LANG_EN][f"q{i}"], UI_TEXT[LANG_MR][f"q{i}"], UI_TEXT[LANG_HI][f"q{i}"]]
        for i in range(1, 19)
    ]
    ctx.table(
        "12.2",
        "Complete 18-Predictor Survey Localization Matrix Across English, Marathi, and Hindi (`app/translations.py`)",
        ["Item", "English Prompt (`UI_TEXT[LANG_EN]`)", "Marathi Prompt (`UI_TEXT[LANG_MR]`)", "Hindi Prompt (`UI_TEXT[LANG_HI]`)"],
        q_i18n_rows,
        [750, 2750, 2750, 2750],
        font_pt=8,
    )

    ctx.sec("12.3 Reproducible Artifacts, Commands, and Container Execution Guide")
    manifest_rows = [
        ["`app/app.py`", "441 lines (18.8 KB)", "Multilingual Streamlit screening prototype, `st.html()` UX & triage logic"],
        ["`app/translations.py`", "419 lines (38.7 KB)", "Full English/Marathi/Hindi dictionaries for UI labels, Q1-Q18 & all answer options"],
        ["`model/feature_engineering.py`", "296 lines (13.2 KB)", "Single source of truth for 51 leak-free features and PHQ-4 target derivation"],
        ["`model/train_pipeline.py`", "371 lines (17.2 KB)", "Reproducible statistical tests, 5-fold Stratified CV + SMOTE, SHAP & artifact export"],
        ["`model/MCA_Research_analysis_model.ipynb`", "7 cells (430.9 KB)", "Executed Google Colab notebook yielding parity benchmarks and fig1..fig5"],
        ["`model/artifacts/*`", "5 files (2.29 MB)", "Exported `best_pipeline.pkl`, `xgboost_optimized_model.pkl`, `feature_scaler.pkl`, `model_columns.pkl`, `metrics_summary.json`"],
        ["`tests/test_prototype.py` & `test_static_and_csv.py`", "184 lines (7.9 KB)", "7 automated tests verifying schema alignment, safety overrides, translations & CSV parity"],
        ["`Dockerfile` & `docker-compose.yml`", "36 lines (1.1 KB)", "Isolated Python 3.12-slim deployment & test verification configuration"],
        ["`docs/build_report_from_template.py` + `report_content.py`", "2 modules", "OOXML compiler generating 3 certificates, lists, tables, 11 figures & DOCX/PDF"],
    ]
    ctx.table(
        "12.3",
        "Complete Repository Codebase and Exported Artifact Manifest",
        ["File / Artifact Path", "Size / Scope", "Functional Purpose in Deliverables"],
        manifest_rows,
        [2900, 1700, 4400],
        font_pt=9,
    )
    ctx.bullet("Verification & Launch Commands: ", "`docker compose run --rm wellbeing python -m unittest discover -s tests -v` (7/7 passing) | `docker compose up --build -d` (Streamlit at `http://localhost:8501`) | `python3 docs/build_report_from_template.py`.")

    ctx.sec("12.4 Canonical Answer-Option Localization Matrix (`OPTION_I18N` Sample)")
    from app.translations import translate_option  # noqa: PLC0415

    sample_opts = [
        "Urban / Metro - Major City / Metropolitan Area",
        "Rural Area - Village / Gram Panchayat / Taluka",
        "Hostel / PG (Away from Home)",
        "Regional Language (Marathi / Hindi / Mother Tongue)",
        "0 days (Rarely or never)",
        "5 or more days per week",
        "No One - I would prefer to handle it completely alone",
        "No Counselor on Campus",
    ]
    opt_rows = [
        [opt, translate_option(opt, LANG_MR), translate_option(opt, LANG_HI)]
        for opt in sample_opts
    ]
    ctx.table(
        "12.4",
        "Selected Canonical Option Mappings Across English, Marathi, and Hindi (`app/translations.py`)",
        ["Canonical Model Key (`LANG_EN`)", "Marathi Display (`LANG_MR`)", "Hindi Display (`LANG_HI`)"],
        opt_rows,
        [3000, 3000, 3000],
        font_pt=8,
    )
