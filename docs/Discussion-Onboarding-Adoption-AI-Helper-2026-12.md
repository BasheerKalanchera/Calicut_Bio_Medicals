# Cabio Sales OS
# Onboarding, Adoption & In-App AI Assistance Strategy

**Discussion Paper – Revised Edition**  
**Date:** 8 December 2026  
**Status:** Proposed strategy for leadership and expert review. Nothing here has been decided yet; the review history is in section 13.  
**Prepared by:** Basheer  
**Related document:** the strategy built on this paper, for leadership approval, is `docs/Onboarding-and-Adoption-Strategy-2026-12.md`. This paper is its research basis: sources, review history and technical notes.

---

## 1. Executive Summary

### 1.1 Purpose

This paper proposes an approach for successfully introducing Cabio Sales OS to the sales organization, establishing consistent usage, and progressively helping users become more effective through contextual guidance and AI-assisted support.

The objective is not simply to train employees to use a new application. It is to establish a new way of managing sales performance across Cabio.

Cabio Sales OS represents a shift from an activity-centric CRM towards a sales operating system built around:

**Target Planning → Coverage Planning → Account Management → Opportunity Management → Target Achievement**

For this transformation to succeed, three distinct outcomes must be achieved:

1. **User onboarding:** Salespeople and managers understand how to use the application.
2. **Operational adoption:** Users incorporate the application into their daily and weekly working habits.
3. **Business adoption:** Managers and salespeople use the information and workflows to make better sales decisions and improve performance.

Training, documentation and in-app assistance support these outcomes, but they cannot independently deliver them.

Management engagement, clear business processes, useful workflows and consistent operating habits will ultimately determine whether Cabio Sales OS becomes the organization's primary sales management platform.

### 1.2 Key findings

The research and assessment identify the following priorities:

- Salespeople need to understand how the application helps them achieve their targets, rather than viewing it as another activity-reporting system.
- Managers must lead adoption by using Cabio Sales OS for pipeline reviews, coaching, forecasting and performance management.
- Quarterly targets and coverage plans must be established before the full sales operating model can become operational.
- The application should provide contextual assistance at the point where users need it.
- Short, task-based videos and personal training are appropriate for the initial rollout.
- Usability should be assessed by observing real users completing real business tasks.
- Adoption must be monitored beyond the initial training period.
- AI-assisted support has potential, but should be introduced only after the core workflows and help content have matured.

### 1.3 Recommended approach

The proposed strategy has four workstreams:

| Workstream | Primary objective |
|---|---|
| A. Organizational readiness | Align leadership, managers, targets and responsibilities |
| B. User onboarding | Enable users to perform essential business workflows |
| C. Operational adoption | Establish consistent usage and management practices |
| D. Intelligent assistance | Introduce AI-supported guidance when justified by actual demand |

The recommended approach is incremental. It prioritizes existing capabilities, small usability improvements and management discipline before introducing additional functionality.

### 1.4 Questions for reviewers

Please say where you agree, disagree or would add something. In particular:

1. Do you agree that rollout success depends more on managers and working habits than on training material, and that the low use of planning, reviews and reports at Cabio is mainly a management and habit problem rather than a screen-design problem?
2. Is in-app guidance worth building for a team of this size, or is a strong personal launch plus short videos enough?
3. Is the proposed usability assessment (section 6), observing about five salespeople and every active manager, realistic and sufficient for a small team, or would you test differently?
4. Which of the UX improvements in section 7 would you do first?
5. Would you build the AI helper (section 9) at all at this stage? If so, is starting with how-to questions only (no customer data) the right first step, and are the safeguards sufficient?

---

## 2. Cabio's Current Situation

### 2.1 Business context

Cabio is a medical equipment distributor operating in Kerala and Karnataka.

The Sales OS was developed to address limitations in traditional CRM usage, where sales activities are recorded but their relationship to revenue outcomes is not sufficiently visible.

The intended operating model connects:

- Corporate and SBU targets.
- Individual salesperson targets.
- Quarterly account coverage plans.
- Customer and stakeholder relationships.
- Sales opportunities and pipeline.
- Activities and next actions.
- Revenue achievement.

At Cabio, the coverage plan and the salesperson's target are one plan. A salesperson's quarterly target is built from the hospitals they will cover, each with a visit frequency and an expected amount, on the Target & Coverage Planning screen. The target is the sum of those hospital amounts.

The application serves sales executives, managers and leadership across two Strategic Business Units:

- Imaging.
- Critical Care.

### 2.2 Current adoption observations

A usage assessment conducted on 1 December 2026, using live database counts and one week of server logs, found:

- The application was being used daily as a visit diary.
- Planning, manager reviews and reports were used by one senior manager or by nobody.
- No salesperson had a quarterly target configured.
- No coverage plans had been submitted for approval.

The absence of targets and plans has an important consequence.

The salesperson's My Work screen cannot provide meaningful target-related information, and Target vs Actuals has nothing to compare.

As a result, the application risks being perceived as a management reporting tool rather than a system that helps salespeople achieve their objectives.

These observations suggest a management and operational adoption challenge. However, usability testing and subsequent feedback are needed to establish the relative contribution of management practices, business-process understanding and interface usability.

### 2.3 Existing onboarding capabilities

As of 8 December 2026:

| Capability | Current status |
|---|---|
| In-app help | Available on seven screens |
| Empty-state guidance | Mostly displays missing-data messages without suggesting the next action |
| First-time onboarding checklist | Not implemented |
| First-time contextual hints | Not implemented |
| Usage analytics | Weekly checks using database counts and server logs |
| Explainer videos | Twelve planned; two created |
| AI assistance | Not implemented |
| Help-content administration | Approved, not yet implemented |

### 2.4 Training and feature freeze

Personal training visits are scheduled to begin on 11 December 2026.

Twelve short explainer videos are planned, covering everyday tasks. Completed videos are stored in a shared Google Drive folder and distributed to the team.

A feature freeze is also in place.

New capabilities will be held back until adoption improves. Small improvements to existing functionality are permitted, including:

- Better empty-state messages and action buttons.
- Additional contextual help.
- Video links.
- Usability fixes identified during testing.

This is a sensible approach to avoid increasing the learning burden during the initial rollout.

---

## 3. Adoption Strategy: Three Stages of Success

A successful rollout must distinguish between learning the application, using it consistently and deriving business value from it.

### 3.1 Stage 1 – User onboarding: Can I use it?

The first objective is to ensure that each salesperson and manager can independently perform essential tasks.

Interventions:

- Role-based training.
- Practical demonstrations.
- Task-based videos.
- Contextual help.
- Hands-on exercises.
- Basic troubleshooting support.

Success criteria:

- Users can navigate the application.
- Users can complete their essential workflows.
- Users understand the meaning of important business concepts and fields.
- Users can perform common operations without continuous trainer assistance.

### 3.2 Stage 2 – Operational adoption: Do I use it?

The second objective is to incorporate the application into the organization's daily and weekly working habits.

Interventions:

- Manager-led reviews.
- Target and coverage planning.
- Regular Opportunity updates.
- Next-action discipline.
- Weekly monitoring.
- Zone-level champions.

Success criteria:

- Targets and plans are configured and maintained.
- Salespeople regularly review My Work.
- Opportunities are updated.
- Next actions are recorded and completed.
- Managers conduct reviews using the application.

### 3.3 Stage 3 – Business adoption: Does it help me?

The ultimate objective is to make Cabio Sales OS an effective sales management environment.

Interventions:

- Pipeline reviews.
- Account prioritization.
- Coverage optimization.
- Performance coaching.
- Forecasting.
- Management decisions based on application data.

Success criteria:

- Salespeople understand which accounts and opportunities contribute to their targets.
- Managers identify pipeline gaps and provide relevant coaching.
- Account coverage is aligned with business priorities.
- Pipeline visibility and forecast quality improve.
- The organization increasingly relies on Cabio Sales OS as its authoritative sales information source.

Training completion alone must not be treated as evidence of successful adoption.

---

## 4. Organizational Readiness and Management-Led Adoption

### 4.1 Managers must lead adoption

The research consistently identifies management engagement as an important factor in successful CRM adoption.

Managers must visibly use the application rather than simply asking their teams to update it.

If pipeline reviews, forecasts and coaching continue to happen through spreadsheets, the application risks becoming an additional reporting obligation.

Cabio should therefore establish a clear principle:

**Information already maintained in Cabio Sales OS should not routinely be requested again through separate spreadsheets or reporting mechanisms.**

The application should become the authoritative source for sales information.

### 4.2 Establish a sales management operating rhythm

The following operating rhythm is proposed.

| Frequency | Salesperson responsibility | Manager responsibility |
|---|---|---|
| Daily | Review My Work, complete activities and update next actions | Review exceptions and provide support |
| Weekly | Update Opportunities and follow-ups | Review pipeline, stalled Opportunities and next actions |
| Monthly | Review target achievement and account coverage | Review performance and provide coaching |
| Quarterly | Prepare the next-quarter coverage plan | Establish targets, review and approve plans |

This operating rhythm should be reflected in how managers conduct their regular meetings.

### 4.3 Targets and coverage plans as launch-readiness dependencies

Target Planning and Coverage Planning are foundational to the Cabio Sales OS operating model.

The current training plan already establishes that managers configure their team's targets first, followed by salespeople preparing and submitting their plans.

The immediate objective is to establish targets and plans for January–March 2027, given that the October–December quarter ends on 31 December 2026.

The following readiness conditions are proposed:

1. Managers understand the target allocation process.
2. Managers split their team's quarterly targets across salespeople.
3. Salespeople build their quarterly plan — the hospitals they will cover, with a visit frequency and an expected amount for each — and send it for approval.
4. Managers review and approve or return those plans.
5. Salespeople understand how Opportunities and next actions contribute to target achievement.

Basic application training can take place before these conditions are fulfilled. However, completion of the operational onboarding programme should include successful execution of the relevant planning workflows.

### 4.4 Roles and responsibilities

| Role | Primary responsibility |
|---|---|
| Leadership | Sponsor the transformation and reinforce the operating model |
| General Manager and Admin | Set brand-wise targets and monitor business performance |
| SBU and Area Managers | Split targets across their salespeople, approve plans, drive team adoption, review pipelines and coach salespeople |
| Zone Champions | Provide first-level assistance to colleagues |
| Product / Project Owner | Monitor adoption, prioritize improvements and maintain help content |
| Salespeople | Build and maintain their quarterly plan, Opportunities and next actions |

Zone champions should be selected from respected and approachable team members. Their responsibilities and available time should be agreed rather than treating the role as an honorary appointment.

### 4.5 Support and escalation

A simple support structure should be established:

1. **Self-service:** Contextual help, videos and AI assistance when available.
2. **Zone champion:** Common application usage questions.
3. **SBU or Area Manager:** Business-process and policy questions.
4. **Project support:** Application defects, access issues and technical problems.

This prevents routine questions from being directed unnecessarily to the development team.

---

## 5. User Onboarding and In-App Guidance

### 5.1 Principles

The preferred approach is to provide assistance where the user performs the task, rather than expecting users to remember information from a training session.

Four established patterns are relevant:

| Pattern | Purpose |
|---|---|
| Helpful empty states | Explain what is missing and suggest the next action |
| First-steps checklist | Provide a structured introduction to essential tasks |
| First-time hints | Explain unfamiliar features when first encountered |
| Contextual help | Provide information about the current screen |

### 5.2 Recommended implementation

**Implement immediately:**

1. Improve empty screens so they explain the next step and provide a relevant action button.
2. Add contextual help to remaining screens.
3. Keep explainer videos short and task-based.
4. Link relevant videos from the matching contextual help panel.

For example:

Instead of:

"No activities logged yet."

Use:

"No visits logged yet. Log your first visit to this hospital."

Provide a direct Log Activity action.

### 5.3 Explainer videos

The twelve planned videos should remain focused on individual tasks.

Examples from the plan:

- Using the My Work screen.
- Closing a next action and setting the next one.
- Adding a new customer.
- Logging an activity at a customer.
- Adding a new Opportunity.
- Moving an Opportunity through its stages.
- Giving a colleague a split.
- Converting a marketing lead into an Opportunity.

Videos should ideally be approximately two minutes long.

They should be accessible from the relevant help panel and suitable for mobile viewing.

The current Google Drive arrangement can be retained during the initial rollout, using demonstration data only. The folder is shared as "anyone with the link can view", so every salesperson can open a video from the help panel or a WhatsApp message without being given Google access one by one; the risk is low because the videos show only a made-up demonstration customer. The shared-folder permissions should be reviewed periodically. Videos can subsequently be hosted on the application's own web address.

### 5.4 Teach the business purpose, not just the operation

Help content should explain both how to perform an operation and why it matters.

For example:

**How to update an Opportunity**

Open the Opportunity, select Edit, update the required fields and save.

**Why it matters**

Keep your Opportunities moving. Update the stage when the Opportunity progresses and record the next action so that you know what needs to happen next and your manager can help remove blockers.

This reinforces the intended sales operating behaviour.

### 5.5 Deferred capabilities

A first-steps checklist and first-time hints are not recommended for the initial rollout.

The team already receives personal training, has zone champions and will receive task-based videos. My Work also provides a daily work list.

These additional capabilities can be reconsidered when new employees join or if onboarding feedback identifies a recurring problem.

---

## 6. Usability Assessment

### 6.1 Objective

The objective is to identify where users struggle to complete real business tasks and distinguish interface problems from insufficient business-process understanding.

Observing users perform tasks is more useful than relying exclusively on questionnaires.

Research from Nielsen Norman Group suggests that small samples can reveal many serious usability problems, although they should not be treated as statistically representative measurements.

### 6.2 Proposed testing methodology

Testing should be incorporated into the personal training visits starting 11 December.

**Participant selection**

Select approximately five salespeople representing:

- Both Imaging and Critical Care.
- Different geographic zones.
- Different levels of sales experience.
- Different levels of comfort with mobile applications.

Every active manager should also be observed performing a real weekly review.

### 6.3 Test scenarios

Include both individual operations and complete workflows.

Examples:

**Individual tasks**

- Close a next action.
- Create a new next action.
- Move an Opportunity to its next stage.
- Find an existing Opportunity.
- Find a customer.

**End-to-end workflow**

1. Find an existing customer.
2. Open an associated Opportunity.
3. Review its current stage and value.
4. Update the Opportunity.
5. Record a next action.
6. Find that action in My Work.

Target vs Actuals should only be tested once the relevant targets have been configured.

### 6.4 Testing rules

- Ask users to attempt tasks before demonstrating the screen.
- Avoid coaching during the test.
- Allow users time to work through difficulties.
- Record hesitation, incorrect selections and assistance required.
- Distinguish usability problems from business-process knowledge gaps.

### 6.5 Measurements

| Measure | What it indicates |
|---|---|
| Task completion | Whether the user completed the task independently |
| Time taken | Whether the process is unnecessarily complicated |
| Errors | Whether the interface or workflow causes mistakes |
| Assistance required | How much trainer intervention was necessary |

After testing, ask two questions:

1. How easy was this task? (1–5)
2. What slowed you down?

### 6.6 Additional assessment methods

The following checks complement direct observation:

- Expert walkthrough of each screen at mobile size.
- Weekly review of existing usage data.
- Recording recurring user questions.
- Reviewing feedback from managers and zone champions.

No new analytics infrastructure is required during the feature freeze.

The existing weekly database and server-log assessment should continue. Because the server log retains approximately seven days of information, weekly results must be recorded in the project progress log for longer-term comparison.

One qualification: screen requests indicate access, not necessarily task completion. Meaningful business-event tracking can be considered later.

---

## 7. UX Improvements to Encourage Adoption

The application should provide tangible value to salespeople and managers.

The following improvements are recommended in priority order.

### 7.1 Make target and coverage planning useful

Salespeople should understand:

- Their quarterly target.
- Which accounts contribute towards it.
- Their current Opportunities.
- Their coverage responsibilities.
- Where additional pipeline or account attention is required.

This is the foundation of the Sales OS value proposition.

### 7.2 Make manager reviews application-driven

Pipeline and next-action screens should become the primary tools for weekly sales reviews.

Managers should use the information to identify:

- Stalled Opportunities.
- Missing next actions.
- Pipeline gaps.
- Accounts requiring additional attention.
- Opportunities requiring coaching or intervention.

### 7.3 Fix the problems identified during usability testing

Prioritize the five most significant problems identified during testing.

Make targeted changes and test them again with other users.

### 7.4 Simplify underused workflows

Focus on the operations that are not happening consistently:

- Closing next actions and setting subsequent actions.
- Moving Opportunities through stages.
- Reviewing target achievement.
- Preparing and maintaining coverage plans.

Remove unnecessary steps and avoid asking users to enter information already available to the application.

### 7.5 Improve next-step guidance

Where appropriate, suggest the next sensible action within the workflow.

For example, after logging a customer visit, make scheduling a follow-up an obvious next step.

### 7.6 Maintain the feature freeze

Avoid introducing new capabilities until the core workflows are being used consistently.

However, necessary defect corrections, usability improvements and security fixes should not be unnecessarily delayed.

### 7.7 My Work as the salesperson's daily command centre

My Work should progressively become the primary landing experience for salespeople.

It should help answer:

1. What am I expected to achieve?
2. Which Opportunities and accounts need my attention?
3. What actions should I complete today?
4. How am I progressing towards my target?

Potential future enhancements include target progress, pipeline coverage, overdue next actions and accounts requiring attention.

These are product-direction considerations, not immediate feature commitments.

Pipeline value, weighted pipeline and actual revenue achievement must remain clearly distinguished.

---

## 8. Measuring Adoption and Business Effectiveness

### 8.1 Adoption scorecard

The existing weekly usage assessment should evolve into a broader adoption scorecard.

| Dimension | Suggested measurement |
|---|---|
| Target planning | Percentage of salespeople with a quarterly target set by their manager |
| Coverage planning | Percentage with a submitted and approved hospital-wise plan |
| Opportunity management | Percentage of active Opportunities updated within the agreed review period |
| Next-action discipline | Percentage of active Opportunities with valid next actions |
| Manager adoption | Percentage of managers conducting application-based reviews |
| User independence | Percentage of users completing essential tasks without assistance |
| Support dependency | Number of recurring how-to questions |
| Business effectiveness | Pipeline coverage, forecast quality and target achievement |

Measurements should distinguish between leading and lagging indicators.

**Leading indicators** show whether the desired working habits are being established.

**Lagging indicators** show whether the new operating model is contributing to improved business performance.

Revenue outcomes may take longer to materialize and should not be treated as the only measure of early adoption.

### 8.2 30/60/90-day assessment

**Day 30 – Establish adoption**

Review:

- Training completion.
- Target configuration.
- Coverage plan preparation.
- Manager engagement.
- Common usability problems.
- Recurring user questions.

**Day 60 – Improve adoption**

Review:

- Opportunity maintenance.
- Next-action completion.
- Manager coaching.
- Individual user adoption.
- Remaining process and usability gaps.

**Day 90 – Evaluate effectiveness**

Review:

- Whether the management operating rhythm is established.
- Whether coverage plans guide field activities.
- Whether pipeline visibility is improving.
- Whether users operate independently.
- Which additional capabilities are now justified.

The weekly adoption records should provide the baseline for these assessments.

---

## 9. AI-Assisted Help Inside Cabio Sales OS

### 9.1 Opportunity

AI-assisted help can make it easier for users to obtain answers without searching manuals or contacting managers for routine questions.

Several software companies have introduced in-app assistants that answer questions using their own help articles.

The central principle is that the assistant should be grounded in approved organizational content.

### 9.2 Recommendation: Introduce AI incrementally

The AI helper should not be implemented immediately.

The first priority is to establish the core sales operating habits, improve contextual help and understand the questions users actually ask.

Log recurring how-to questions for 30 days after training.

Build Phase 1 only if all three hold: usage has gone up, as Cabio's December training plan defines it; the same questions keep coming; and a conversational assistant offers an advantage over improving the existing help content. It would be a new capability, so it needs its own plan and decisions before any build.

### 9.3 Proposed phases

| | Phase 1 – How-to assistance | Phase 2 – Personal data assistance |
|---|---|---|
| Questions | How do I perform a task? | What is happening in my sales pipeline? |
| Information source | User Manual and contextual help | User-authorized business records |
| Customer data sent to AI provider | None intended | Yes, subject to approval and controls |
| Main risk | Incorrect or outdated instructions | Privacy, authorization and inaccurate answers |
| Implementation | Relatively small | Separate design and implementation exercise |

A rough estimate of one to two weeks of build and testing for Phase 1 is indicative only and must be validated through a separate technical plan.

### 9.4 Phase 1 – How-to helper

The assistant would be accessible through the existing help drawer.

Users could ask questions such as:

- How do I move an Opportunity to Negotiation?
- How do I add a stakeholder?
- How do I build my quarterly plan?
- What does this screen mean?

The system would:

1. Retrieve relevant help articles.
2. Send the relevant content and question to the AI model.
3. Generate an answer based on the retrieved material.
4. Provide a reference to the source article.
5. Say it does not know when the documentation does not contain the answer.

The assistant should also provide suggested questions based on the screen being viewed.

Examples:

| Screen | Suggested question |
|---|---|
| Opportunity | How do I change the stage? |
| Customer | How do I add a stakeholder? |
| Target & Coverage Planning | How do I set a hospital's visit frequency? |
| My Work | How do I close a next action? |

### 9.5 Phase 2 – Questions about personal business data

A future version could support read-only questions such as:

- Which of my Opportunities have no next action?
- Which Opportunities are currently open?
- What activities did I log this week?

The assistant would use explicitly defined business-service functions and the signed-in user's authorization context.

It must not have unrestricted database access.

### 9.6 Additional safeguards

The following safeguards are required.

**Accuracy**

- Answers must be grounded in retrieved content.
- Source references should be provided.
- Unsupported answers should be rejected.
- User feedback should be reviewed.

**Content governance**

- Assign an owner for help content.
- Maintain version history.
- Review documentation when workflows change.
- Track the content version used to generate an answer.

**Privacy**

- Clearly instruct users not to enter customer-sensitive information in Phase 1.
- Apply appropriate input redaction and retention controls.
- Review the AI provider's data-handling and retention terms.
- Obtain explicit leadership approval before introducing customer data in Phase 2.

**Security**

- Keep API keys on the server.
- Enforce user-level and SBU-level authorization.
- Expose only approved read-only functions.
- Test cross-user and cross-SBU access restrictions.
- Log tool invocations and authorization outcomes.

**Cost control**

- Establish monthly spending limits.
- Apply per-user daily question limits.
- Monitor actual usage and costs.

**No AI-generated financial calculations**

The AI must not independently calculate revenue totals, pipeline values or target achievement percentages.

It should retrieve values already calculated by Cabio's backend services or direct users to the relevant application screen.

### 9.7 AI evaluation before release

Before deployment, prepare a small evaluation dataset based on actual training questions.

For each question, define:

- Expected answer.
- Approved source article.
- Acceptable answer variations.
- Cases where the assistant must say it does not know.

This provides a more meaningful release assessment than simply checking whether the chatbot responds.

---

## 10. Implementation Roadmap

The following sequence is recommended.

| Stage | Activities | Expected outcome |
|---|---|---|
| 1. Organizational preparation | Leadership alignment, targets, champion identification and review cadence | Organization ready |
| 2. Initial onboarding | Training visits from 11 December, usability tests and question logging | Users understand core workflows |
| 3. Planning activation | Managers set January–March targets; salespeople build and send their plans; managers approve them | Planning capabilities become operational |
| 4. Initial UX improvements | Empty states, contextual help, video links and priority usability fixes | Reduced user friction |
| 5. Adoption monitoring | Weekly scorecard and 30/60/90-day reviews | Consistent adoption assessment |
| 6. AI feasibility assessment | Analyse recurring questions and evaluate help-content quality | Evidence-based AI decision |
| 7. Phase 1 AI implementation | Separate plan, approval, development and testing if justified | Intelligent how-to assistance |
| 8. Phase 2 evaluation | Security, privacy and business-value assessment | Decision on personal-data assistance |

The feature freeze should remain in place throughout the initial adoption period, subject to the exception for essential fixes.

---

## 11. Decisions Required from Leadership

The following decisions are proposed for discussion and approval.

| # | Decision | Proposed direction |
|---|---|---|
| 1 | Adoption ownership | Leadership and sales management jointly own organizational adoption |
| 2 | Sales management rhythm | Weekly pipeline reviews using Cabio Sales OS |
| 3 | Target and coverage planning | Complete January–March planning cycle |
| 4 | Zone champions | Identify one champion per zone |
| 5 | Reporting discipline | Avoid parallel spreadsheets for information already maintained in Sales OS |
| 6 | UX improvements | Approve small improvements under the existing feature freeze |
| 7 | Adoption monitoring | Introduce weekly measurements and 30/60/90-day reviews |
| 8 | AI helper | Defer implementation until demand is validated |
| 9 | AI data access | Require separate leadership and security approval before Phase 2 |

---

## 12. Conclusion

Cabio Sales OS should not be treated as another software application being introduced to the sales team.

It represents a change in how Cabio plans, executes and manages sales.

The initial rollout must therefore focus on establishing the operating model, helping users understand their responsibilities and ensuring managers consistently use the system to guide their teams.

The immediate priorities are:

1. Establish quarterly targets and coverage plans.
2. Ensure managers lead the adoption process.
3. Train users on complete business workflows.
4. Improve usability based on direct observation.
5. Establish measurable adoption outcomes.
6. Introduce AI assistance only when the underlying help content and actual user demand justify it.

The long-term objective is straightforward:

**Every salesperson should understand what they need to achieve, which accounts and opportunities will help them achieve it, and what actions they need to take next.**

**Every manager should use Cabio Sales OS to guide, support and improve their team's performance.**

The application should become the natural operating environment for managing sales, rather than another system in which people are required to enter information.

---

## 13. Review History

**First expert review (8 December 2026).** One expert reviewed the first version and agreed with its main lines: rollout depends on managers and habits, and the AI helper should wait. The paper was changed as follows:

1. Targets and plans added as the missing link (sections 2.2 and 4.3). The reviewer asked for them as a condition before training; since a salesperson can plan only after the manager sets the target, they are shown as something the training produces, as Cabio's training plan already arranges.
2. Feature freeze clarified (section 2.4): new capabilities wait; small fixes to what exists do not.
3. Checklist and first-time hints deferred (section 5.5); the empty-screen buttons, contextual help and video links stay.
4. Usability test adjusted (section 6): every active manager instead of five; tasks attempted before coaching; a few tasks instead of five; a two-question follow-up instead of a 10-question form; the existing server log instead of new screen tracking.
5. UX improvements reordered (section 7): planning and manager reviews first; simplification aimed at the workflows that are not happening.
6. AI helper (section 9): demand checked first by logging questions for 30 days; a rule that the AI never calculates ₹ figures or percentages itself; suggested questions per screen for mobile use.

**Second pass (8 December 2026).** Found the changes consistent and asked for four small clean-ups, all made: section numbering, a test task that needed a target to be set first, the summary's mention of the checklist and hints, and how weekly figures are kept beyond the server's one-week log.

**Revised edition (8 December 2026, Basheer).** Restructured around three stages of adoption, a management operating rhythm, roles and responsibilities, an adoption scorecard and a list of decisions for leadership. Facts checked against Cabio's records before it replaced the earlier version: the coverage plan and the target as one plan, Cabio's manager roles, the list of planned videos and the zones covered.

Further reviewers' comments are welcome on the questions in section 1.4.

---

# Appendix A – Research Basis and Sources

## A1. Rollout and adoption

The following practitioner sources were found by web search on 8 December 2026:

- Apollo – Rolling out a sales platform to a team of 20 reps.
  https://www.apollo.io/insights/how-do-i-roll-out-a-new-sales-engagement-platform-for-a-team-of-20-reps
- Apollo – Getting an SDR team to adopt a new platform.
  https://www.apollo.io/insights/how-do-i-ensure-my-sdr-team-actually-adopts-the-new-sales-platform-im-rolling-out
- HubSpot – CRM change management.
  https://blog.hubspot.com/marketing/crm-change-management
- Pipedrive – Ways to foster CRM adoption.
  https://www.pipedrive.com/en/crm/setup/ways-to-foster-crm-adoption
- G2 – New software mistakes.
  https://learn.g2.com/new-software-mistakes
- SugarCRM – CRM Adoption Playbook.
  https://www.sugarcrm.com/wp-content/uploads/2021/09/CRM-Adoption-Playbook_EN.pdf
- WalkMe – CRM adoption.
  https://www.walkme.com/blog/crm-adoption/
- Whatfix – Enterprise software rollout plan.
  https://whatfix.com/blog/enterprise-software-rollout-plan/
- Whatfix – CRM implementation.
  https://whatfix.com/blog/crm-implementation/

## A2. In-app guidance and usability

- Intercom – Product tours and first-use onboarding.
  https://www.intercom.com/blog/product-tours-first-use-onboarding/
- Nielsen Norman Group – Empty-state design.
  https://nngroup.com/articles/empty-state-interface-design
- Nielsen Norman Group – Onboarding tutorials.
  https://www.nngroup.com/articles/onboarding-tutorials/
- Nielsen Norman Group – Help and documentation.
  https://www.nngroup.com/articles/help-and-documentation/
- Nielsen Norman Group – Usability testing 101.
  https://www.nngroup.com/articles/usability-testing-101/
- Fox (2015), Federal Committee on Statistical Methodology – Small-sample usability testing.
  https://www.fcsm.gov/assets/files/docs/C2_Fox_2015FCSM.pdf

## A3. AI-assisted help

The same search found announcements and articles from Smartsheet, N-able, Zendesk and Userpilot concerning in-app AI assistants during 2025–2026.

The general pattern identified was the use of organizational help content as the information source for conversational assistance.

The search did not find independently verified performance statistics for these implementations.

## A4. Cabio-specific evidence

The recommendations also draw on the following internal project information:

- Usage assessment dated 1 December 2026, based on live database counts and a week of server logs.
- Application implementation status as of 8 December 2026.
- Explainer video plan approved on 3 December 2026.
- December training plan dated 8 December 2026.
- Cabio financial-year quarter calendar (April–March).
- Cabio's business rules for target planning, under which a target is built from the hospitals a salesperson covers.

## A5. Evidence limitations

The research for this paper was conducted by web search on 8 December 2026.

Most external sources are produced by companies selling CRM, sales or in-app assistance software. Their recommendations should therefore be treated as practitioner guidance rather than independent empirical evidence.

Nielsen Norman Group provides independent usability research.

No source specifically focused on Indian medical equipment distribution field-sales organizations.

The adoption hypotheses and recommendations in this paper should be validated through Cabio's own rollout observations and measurements.

---

# Appendix B – Technical Notes for Future AI Implementation

## B1. Phase 1 architecture

- Backend: Existing FastAPI application.
- AI integration: Server-side Anthropic Messages API.
- API credentials: Stored securely on the server.
- Knowledge source: User Manual and contextual help content.
- Retrieval: Start with simple keyword-based retrieval over structured help articles.
- Vector database: Not required initially.
- Frontend: Existing Material UI help drawer extended with a conversational interface.

## B2. Phase 2 architecture

- Expose explicitly defined read-only business-service functions.
- Execute lookups under the authenticated user's authorization context.
- Preserve SBU and row-level access restrictions.
- Return structured results calculated by deterministic backend services.
- Do not expose unrestricted database queries to the AI model.
- Do not permit AI-generated modifications to business records.

The actual database authorization mechanism must be verified before relying on existing Row-Level Security policies.

## B3. Implementation principle

The AI helper should be an additional interface to existing business capabilities and approved knowledge, not a separate source of business truth.

All calculations, permissions and business rules remain within the existing Cabio Sales OS backend.
