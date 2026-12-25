**Workforce Attrition & Retention Decision-Support Case Study (Databricks AI/BI)
Executive Framing & Business Question**

**Core Workforce Question**: Where is voluntary attrition concentrating across business units and job roles, why is it happening, what risks are emerging next, and what targeted retention choices give leadership the highest return on investment?
Using the public IBM HR Analytics dataset (**1,470 employee records; 237 total leavers; 16.1% enterprise attrition baseline**) in **Databricks AI/BI**, this end-to-end decision-support project pairs **Lean Six Sigma 80/20 Pareto root-cause analysis** with **AI-accelerated analytics (Databricks Assistant / Genie)** to move from raw data to executive action.

1. **What Is Happening (Descriptive Findings)**
• **Department Concentration**: Voluntary turnover is disproportionately concentrated in **Sales (20.63%)** and **Human Resources (19.05%)**, compared to **Research & Development (13.84%)**.
• **80/20 Pareto Role Concentration**: Out of 9 job roles, just **four roles drive ~84% of all 237 leavers**—crossing the classic 80% Pareto threshold:
 1. **Laboratory Technician**: 62 leavers
 2. **Sales Executive**: 57 leavers
 3. **Research Scientist**: 47 leavers
 4. **Sales Representative**: 33 leavers
• **Leading Risk Indicators**: Low job satisfaction tiers and sustained overtime hours act as early-warning precursors to voluntary exits, particularly in entry-to-mid individual contributor bands.

2. **So What? (Why It Matters to the Business)**
• **Concentrated Operational Disruption**: Because **84% of exits** occur in just 4 roles, broad, enterprise-wide retention programs waste budget while leaving frontline R&D lab capacity and revenue-generating Sales coverage exposed.
• **Preventable Fire-Drill Backfills**: Without tracking leading indicators (overtime load, promotion lag, and engagement scores), HR Business Partners are forced into reactive, high-cost emergency recruiting rather than proactive workforce planning.

3. **Now What? (Strategic Options & Trade-Offs for Leadership)
Option A: Targeted Role-Specific Retention & Workload Rebalancing (Recommended First Move)
• Action**: Focus immediate interventions exclusively on the **top 4 Pareto roles** (Laboratory Technicians, Sales Executives, Research Scientists, Sales Representatives)—auditing overtime thresholds, clarifying promotion/career-path milestones, and conducting stay interviews with high-risk cohorts.
• **Pros**:
 • Concentrates HR and budget resources on the **84% turnover driver** for rapid, measurable impact.
 • Directly addresses root causes (burnout/overtime and career stagnation) without inflating base payroll across the entire company.
• **Cons**:
 • Requires active partnership and change management from frontline managers in Sales and R&D.
 • Takes 1–2 quarters to reflect in rolling 12-month attrition figures.
**Option B: Targeted Compensation & Variable Incentive Band Adjustment (Sales & Lab Tech Focus)
• Action**: Benchmark market compensation and commission/shift differentials specifically for **Sales Executives/Representatives** and **Laboratory Technicians** where external poaching risk is highest.
• **Pros**:
 • Fast to execute once approved; immediately improves offer competitiveness and reduces short-term external attrition.
• **Cons**:
 • Higher recurring fixed/variable payroll cost.
 • Does not solve non-monetary drivers (manager span of control, overtime burnout, or lack of career progression) if deployed alone.
**Option C: Enterprise-Wide Engagement Survey & Broad Retention Bonus Rollout
• Action**: Launch an organization-wide engagement campaign and uniform retention stipend across all 9 job roles.
• **Pros**:
 • Simple to administer uniformly with minimal analytical segmentation.
• **Cons**:
 • **Lowest ROI**: Dilutes budget across low-attrition roles (e.g., Research Directors and Managers) while under-funding the critical 4 roles driving 84% of exits.

4. **Pre-Defined Success Measures (Tracking Outcomes)**
To evaluate whether chosen talent strategies achieve their intended outcomes, success is measured against four pre-defined KPIs over a 2-quarter horizon:
1.**Pareto Role Attrition Reduction**: Reduce voluntary turnover across the top 4 roles by **15%–20%** within 6 months.
2. **90-Day & 12-Month New-Hire Retention**: Increase new-hire retention in Sales and Lab Technician cohorts to >**90%**.
3. **Leading-Indicator Overtime Threshold**: Reduce chronic overtime (OverTime = Yes) among high-performing ICs by 25% via capacity rebalancing.
4. **Fire-Drill Reduction**: Shift >70% of Sales and R&D requisitions from reactive backfill to proactive pipeline planning.

**Tools & Methodology**
• **Platform**: Databricks AI/BI Dashboards & Databricks Assistant (Genie)
• **Analytical Framework**: Lean Six Sigma 80/20 Pareto Root-Cause Analysis, Leading-Indicator Risk Modeling, Executive Decision-Support Storytelling.

**Downstream Executive BI & Process Governance Artifacts**
• **Executive Power BI Scorecard & Statistical AI Drivers**: Mirrors the upstream Databricks AI/BI lakehouse metrics for wide HRBP and leadership distribution—incorporating Power BI’s governed Key Influencers ML visual (isolating OverTime = Yes at 2.92x exit likelihood without exposing raw PII to external chatbots), interactive department slicing, and Row-Level Security (RLS) readiness.
• **Current vs. Future State Swimlane Process Map**: Documents the end-to-end operational workflow across HR Business Partners, People Analytics & BI, and Executive Leaders, replacing reactive spreadsheet joins and 14–21 day exit-reporting lags with automated monthly MBR/QBR threshold alerts (reducing reporting cycle time by ~85% and focusing stay interviews on the top 4 Pareto roles).

![image_1798089276123.png](./image_1798089276123.png "image_1798089276123.png")
![image_1798170289484.png](./image_1798170289484.png "image_1798170289484.png")
![image_1798170309770.png](./image_1798170309770.png "image_1798170309770.png")
