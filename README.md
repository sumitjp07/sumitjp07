<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/header-dark.svg">
  <img src="assets/header-light.svg" alt="Sumit Jitendra Patil, with a git graph of recent pull requests" width="100%">
</picture>

I'm a B.Tech Computer Science student at Pimpri Chinchwad University, Pune (2026–2029). I learn Python and machine learning by building things and by sending pull requests to projects other people maintain, then fixing what review turns up. This winter I'm taking part in Kharagpur Winter of Code (KWoC) 2026.

[Portfolio](https://sumitjp07.vercel.app) and [LinkedIn](https://www.linkedin.com/in/sumitp2007/) and [KWoC 2026 blog](https://dev.to/sumitjp07/my-kwoc-2026-journey-from-a-closed-pr-to-two-merged-pull-requests-a64)

## Pull requests

As a beginner open-source contributor in KWoC 2026, my registered KWoC contributions include the merged ChurchCRM pull requests [#14622](https://github.com/ChurchCRM/CRM/pull/14622) and [#14623](https://github.com/ChurchCRM/CRM/pull/14623). The merged [AI-dev-assistant #1980](https://github.com/imDarshanGK/AI-dev-assistant/pull/1980) and [wizlets #18](https://github.com/SathvikaSingoti/wizlets/pull/18) were outside KWoC.

<!-- PRS:START -->
| Pull request | What it does | Status |
| :-- | :-- | :-- |
| [PuppetMon #187](https://github.com/opencodeiiita/PuppetMon/pull/187) | docs(january): add January contribution plan for sumitjp07 | Merged |
| [wiiwooh #164](https://github.com/opencodeiiita/wiiwooh/pull/164) | docs: expand setup guide with page descriptions and troubleshooting (… | Merged |
| [CRM #14851](https://github.com/ChurchCRM/CRM/pull/14851) | fix(family): identify member in group role errors | Open |
| [CRM #14850](https://github.com/ChurchCRM/CRM/pull/14850) | docs(portal): clarify giving statement eligibility | Open |
| [CRM #14844](https://github.com/ChurchCRM/CRM/pull/14844) | fix(volunteer): treat all-day events as whole day | Open |
| [CRM #14837](https://github.com/ChurchCRM/CRM/pull/14837) | fix(admin): restore provider-only geocoding choices | Open |
| [iqps-go #176](https://github.com/metakgp/iqps-go/pull/176) | feat(search): add since-year filter | Open |
| [wiiwooh #170](https://github.com/opencodeiiita/wiiwooh/pull/170) | docs: add /dev/mock test report (#154) | Open |
<!-- PRS:END -->

## Projects

### [InsightFlow](https://github.com/sumitjp07/insightflow-multiagent)

Upload a CSV or Excel file, ask a question, and five agents in a LangGraph graph turn it into a report. Before the report is written, one of them recomputes the group totals and outlier counts from the raw data. If the numbers don't match, the run loops back.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/insightflow-dark.svg">
  <img src="assets/insightflow-light.svg" alt="InsightFlow pipeline: planner, analyst, research, evaluator, report, with a retry loop from evaluator back to analyst" width="100%">
</picture>

Built with Python, LangGraph, Gemini, pandas, FastAPI, SQLite and ReportLab.

### [Job market skill analyzer](https://github.com/sumitjp07/AI-Job-Market-Skill-Demand-Analyzer)

Role and salary analysis of a Kaggle data science jobs dataset: 9,355 rows, 5,341 after removing duplicates, across 10 job categories. It compares three scikit-learn classifiers and includes a skill gap checker that takes a target role and your skills and lists what's missing. The skill lists are curated by hand because the dataset has no skills column.

Built during the IBM SkillsBuild Data Analytics with AI internship (BharatCares and AICTE).

### [DSA practice](https://github.com/sumitjp07/dsa-python-solutions)

Python solutions to problems from LeetCode, HackerRank, CodeChef and HackerEarth, each with its time and space complexity noted.

## Tools, and where I've used them

| Tool | Where |
| :-- | :-- |
| Python, pandas | InsightFlow, job market analyzer |
| scikit-learn, Matplotlib, Seaborn | Job market analyzer |
| LangGraph, FastAPI, SQLite | InsightFlow |
| JavaScript, CSS | wizlets #18 |
| GitHub Actions | klicky #524, this profile |

<sub>The graph at the top is drawn from my real pull requests by <a href="scripts/build_profile.py">a small Python script</a> that runs daily.</sub>

## Contact

- [Portfolio](https://sumitjp07.vercel.app)
- [LinkedIn](https://www.linkedin.com/in/sumitp2007/)
- Blog: [My KWoC 2026 journey: from a closed PR to two merged pull requests](https://dev.to/sumitjp07/my-kwoc-2026-journey-from-a-closed-pr-to-two-merged-pull-requests-a64)
