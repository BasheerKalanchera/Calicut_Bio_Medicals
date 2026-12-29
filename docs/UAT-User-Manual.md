# Cabio Sales OS — User Manual

**For:** the UAT app as it stands after the move of 20 December 2026.
Checked against the app's screens on 26 December 2026.

How to read this manual: find your role in Part A and follow the "How do
I…" steps. Part B describes each screen in the menu, in menu order. Button
and field names are shown in **bold**, exactly as they appear on screen.

---

## Contents

- Part A — How do I…
  - A1. Everyone: signing in, the menu, the top bar
  - A2. Sales Staff
  - A3. Area Manager and SBU Manager
  - A4. Admin and General Manager
  - A5. Marketing User
- Part B — Screen by screen
- Part C — Rules the app enforces

---

# Part A — How do I…

## A1. Everyone

### Sign in and sign out
- Sign in with your Cabio email and password.
- If you leave the app idle, it signs you out and shows "You were signed out
  due to inactivity. Sign in again to continue."
- **Sign Out** is at the top right.

### Find your way around
- **☰** (top left) opens the menu. The card at its top shows who you are
  signed in as, your role and zone, and your SBU.
- The menu has groups. **REPORTS** and **ADMINISTRATION** start folded;
  press the heading to open them.
- **?** (top right) opens help for the screen you are on. It appears only
  on screens that have a help page.

### The top bar
- **+ Lead** (green) opens the **New Opportunity** form from anywhere.
- **+ Log** opens **Log Activity** from anywhere.
- The bell shows your notifications. Press one to open what it is about:
  the Opportunity, note, comment, marketing lead, plan or target. An urgent
  one (for example an urgent manager note) pops up on screen with
  **Dismiss** and **Review**.
- Marketing Users don't see **+ Lead**, **+ Log** or the bell.

### When you sign in
The app opens on **My Work**. A Marketing User's app opens on **Marketing
Leads**.

If you have next actions due today or overdue, a reminder box appears first.
**Review** opens Next Actions showing everything due by the end of today;
**Dismiss** closes the box and leaves you on My Work.

---

## A2. Sales Staff

Your menu: My Work, Account Management, Opportunity Pipeline, Marketing
Lead Queue, Next Actions, Insights Dashboard, Target & Coverage Planning,
Product Catalog, and the reports under **REPORTS**.

### Start your day with My Work
The app opens on **My Work**. It shows what needs your attention today.
1. On **Summary**, look at the boxes. Press one to open its list.
2. Start with **Overdue next actions**. Press **Done** on a row, say what
   was done and set the next step.
3. Open **Closing date passed**. Open each Opportunity and correct its
   closing date.
4. Open **Not visited in 30+ days** and decide whom to visit or call. After
   the visit, press **Log Activity** on the row.
5. In **My Customers**, see who is marked **Behind plan**.

### Add a new customer
1. Account Management → **Customers** → **+ Add** (or **+ Add Customer**
   inside the New Opportunity form).
2. Fill **Name** and **Zone** (your own zone is filled in for you).
   Parent Customer, Payer Behavior and Customer Type are optional.
3. **Create**. Added from Account Management, the new customer's page
   opens straight away, ready for an Opportunity or a visit.
- If a customer with a similar name already exists, the form shows "Did
  you mean … ? It's already in the directory." Press **Use this one
  instead** rather than creating a second copy. Use **Create Anyway**
  only if it really is a different customer.
- A customer with exactly the same name can't be added twice.
- If you have no territory yet, the form doesn't open; ask your manager
  to set one up.

### Add a contact at a customer
1. Open the customer → **Stakeholders** → **+ Add**.
2. Fill **Name** (the only required field); add Designation, Email,
   Phone, and NPS Score and Sentiment if you know them. Tick **Different
   WhatsApp number?** only if it isn't their phone number.
3. **Create**. To link the contact to an Opportunity: open the
   Opportunity → **Stakeholders** → **+ Link**.
- Check the list first: the app doesn't stop you adding the same person
  twice. A contact can't be deleted; use **Edit** to correct it.

### Create an Opportunity
Every way of creating an Opportunity opens the same **New Opportunity**
form: **+ Lead** in the top bar, **+ Add** on a customer's Opportunities
tab, **+ Add** on a project, or **Convert** on a marketing lead.

1. Fill **Name**, **Account**, **Stage** and **Owner**. If the customer
   isn't in the app yet, **+ Add Customer** adds it without leaving the
   form. Some boxes are filled in for you:
   - From a customer's **+ Add**: the Account, which can't be changed.
   - From a project's **+ Add**: the Account and Project, which can't be
     changed, and the project's name as the **Name**.
   - From **+ Lead** while you are on a customer, project or Opportunity:
     its details, which you can change.
2. Choosing a stage fills **Win Probability %** with that stage's usual
   chance (Lead 5 %, Qualified 20 %, Demo 35 %, Clinical Evaluation 55 %,
   Negotiation 70 %, Order 90 %, Delivery & Installation 95 %, Payment
   Pending 98 %). You can change it.
3. From Qualified onwards, **Indicative Value (Lakhs)** is required. Once
   you add products it is calculated for you and shows "(auto)".
4. More fields appear as the stage goes up:
   - Demo or later: **Demo Start Date** and **Demo End Date**.
   - Negotiation or later: **Expected Closure Date**.
   - Order or later: **PO Number** and **PO Date**. PO Date is required
     from Delivery & Installation onwards and can't be a future date.
   - With **REPEAT_ORDER** as the Lead Source, the demo dates aren't
     asked for, and from Negotiation onwards nor is the closing date.
5. If you set **Win Probability** to 50 % or more before Negotiation, the
   **Expected Closure Date** box appears and must be filled. A high chance
   without a closing date is refused with: "Win Probability is 50% or more
   but there's no expected closure date - add one."
6. Optional: **Project**, **Lead Source**, products (**+ Add Products**,
   then **Done**).
   - If Lead Source is a referral, tick **External referrer (not Cabio
     staff)** and type the name, or leave it unticked and pick a colleague.
7. **Create**. The **First activity** form opens: what happened (the
   conversation that led to this Opportunity), and its first next action,
   which goes to the owner unless you change **Assign To**. **Create**
   again saves all three together; **Cancel** goes back with nothing
   saved. A new Opportunity always starts as Active.

### Skip the demo or closing date with your manager's approval (Fast-Track)
Tick **Fast-Track this Opportunity** (in the create or edit form).
1. **Approved By**: your own manager, or a General Manager.
2. **Reason** (required once an approver is named) and an optional
   **Note**.
- The Demo and Expected Closure Date steps are then not required. PO
  Number, PO Date, products and payment are still required later.
- The manager you name gets a notification.

### Move an Opportunity forward
1. Open it (Opportunity Pipeline, or the customer's Opportunities tab).
2. **Overview** tab → **Edit** → change **Stage** → **Save**.
- If your Win Probability is still the old stage's usual figure, it moves
  to the new stage's figure. If you typed your own figure, it is kept.
- The app checks each stage's requirements on save (see Part C).
- To mark an important Opportunity, tick **High Priority** in **Edit**. You
  can do this up to the Demo stage; after Demo, every Opportunity is High
  Priority automatically.

### Put an Opportunity On Hold, or mark it Lost
In **Edit**, change **Status**.
- **On Hold** needs a **Hold Reason** and a **Reactivation Date** in the
  future. When that date arrives, the Opportunity shows "Reactivation
  Overdue".
- **Lost** needs a **Loss Reason**; if the reason is "Competitor Won", also
  **Competitor Name** and, if you know it, **Competing product** (the model
  the customer chose). Saving with any other reason keeps neither.
- Won and Lost are final: such an Opportunity can't be reopened. If the
  customer comes back, create a new one.

### Mark an Opportunity Won
1. Move it to **Payment Pending** and **Save** — this says delivery and
   installation are done.
2. **Edit** again, set **Status** to **Won**, tick **I confirm full payment
   has been received**, add an optional **Payment Note**, **Save**.
- Won needs PO Number, PO Date and products.
- Won is greyed out ("save at Payment Pending first") until the
  Opportunity has been saved at Payment Pending.
- Part payment or an advance does not count.

### Say why a stage or status changed
Every stage or status change needs a reason. When you press **Save** after
changing either, a **Why this change?** form opens.

If you have an open next action on the Opportunity, the change closes it.
Write **Why the change?** and set the next step. With more than one open,
pick which one to close first. If you have none, your reason is saved as a
Note and you set a next action now.

For **On Hold**, the next action must be due on or before the
re-activation date. For **Won** or **Lost**, it's optional. **Cancel** goes
back to the Edit form with nothing saved.

### Log what you did
Record every visit, call, email or meeting, saying what happened and what
you'll do next. Your manager and colleagues read these records, and the
next person to deal with the customer starts from them.

1. **+ Log** (top bar), **+ Log** on an Opportunity's or customer's
   Activity tab, or **Log Activity** on a row in **My Work**.
2. **Details**: **Type**, **Date & Time** and **Notes**. Pick the customer
   if it isn't already filled in. If the visit was about one Opportunity,
   pick it under **Opportunity (optional)**; otherwise leave it on **None —
   customer-level**.
3. **Next Action**: **Next Action**, **Next Action Due Date**, and
   optionally **Assign Next Action To** someone else. Required for Visit,
   Call, Email, Meeting and Note. The due date starts as tomorrow; change
   it to the real date.
4. **Log**.

**Logging for a colleague.** **Logged For** says whose activity it is. It
starts on **Me (default)**. Change it only when you're recording work a
colleague did, for example a call they asked you to log for them.

**If you already have an open next action.** Close it instead of logging a
new activity. The form shows it in a yellow box, hides **Date & Time**,
**Notes** and the **Next Action** tab, and the button changes to **Close
next action**. Press it to open the closing form, then write what happened
and add the follow-up (see "Finish a next action").
- If there are two or more, they are listed under **Next actions to
  close**. Tick at least one.
- This applies to a Visit, Call, Email, Meeting or Note.
- It is checked separately for each Opportunity, for each project, and for
  the customer when no Opportunity or project is picked. For example, an
  open next action on an Opportunity doesn't stop you logging a visit at the
  customer with no Opportunity picked.
- If you're logging for a colleague, it is their open next action that
  counts.

**Training and events.** Conference/Expo, OEM/Product Training,
Certification, Sales Training, Seminar/Trade Show and Other Development.
The customer is optional and there's no next action. Fill in
**Outcome/Learning** with what you got out of it. Other Development also
needs a **Description**, because the type name alone doesn't say what it
was.

**Relationship Support.** For when you helped a colleague's Opportunity,
for example by introducing them to a contact you know, whichever SBU or
zone it's in. Pick the customer, then the **Related Opportunity**, and
write a **Description** of what you did. There's no next action. It
doesn't change who owns the Opportunity or who gets credit for the sale.

### Finish a next action
1. Find it in any of these places:
   - **Next Actions** → **Pending**;
   - the **Next Actions** tab of the customer, project or Opportunity;
   - **My Work** → **My Next Actions**.
2. Press **Mark to complete** on the row (in My Work the button is
   **Done**). You can close only your own.
3. **Details**: **Type**, **Date & Time** and **What was done?**.
4. **Follow-up**: the next step and its **Due Date**. Required: every
   closed next action sets the next one, so each Opportunity always has
   one planned. The box starts with the old text; change it to the real
   next step.
5. **Complete**.

**Closing several at once.** Your other open next actions on the same
Opportunity are listed under **Also close**. For a next action on a project
or directly on a customer, the list shows the others on that project or
customer. Tick any you finished in the same visit or call.

**When no follow-up is needed.** On a Won or Lost Opportunity, leave the
follow-up empty. For a next action on a customer or project with no
Opportunity, you can tick **This visit produced a new Opportunity**:
**Complete** opens the New Opportunity form, and the next action closes
once that's saved. From a project's next action, the new Opportunity is
created under that project.

### Make your quarterly plan
Your target is set by the person you report to. Your plan is how you mean
to reach it.
1. Open **Target & Coverage Planning**, choose **Quarterly**, and use the
   arrows to pick the quarter.
2. **My Targets** shows your target, in total and by brand, or **Not set
   yet**.
3. Open **My Plans** and press **Plan** next to your SBU (**Continue** for
   a draft, **Revise** for a plan already sent).
4. **Split by Customers**: search for each customer in your area and add
   them, with **Visits**, **Amount (₹ Lakhs)** and **Objective
   (optional)**.
5. **Split by Brand**: a new plan starts with your brand targets filled in.
   Change them until the line says **Fully allocated**, which means the
   brands add up to your customers' total.
6. **Save draft** (only you can see its details) or **Submit for
   approval**.

- A brand planned below its target shows a warning. You can still submit.
- You are also reminded if a customer with High, Medium or Low potential is
  planned at ₹0, or if a colleague in your SBU has planned the same
  customer. You can still submit.
- Revising a plan already sent asks **Why did the plan change?** and sends
  it for a fresh approval. If it was rejected, your manager's note is shown
  at the top.
- **Area Managers and SBU Managers with people reporting to them:** the
  form has three parts. **Own Plan** is your own customers, **My Team** is
  what your people are expected to bring in, by brand, and **Whole plan**
  adds the two.

### See how you are doing
Open **Insights Dashboard**.

**Target vs Actuals** shows your target, **Won (paid)** and **PO
received**.
- Choose **Quarter** or **Year** under **View**, and use the arrows to
  change the period.
- In **Quarter**, **Won %** is measured against your plan. A missing, draft
  or rejected plan shows **No approved plan**.
- In **Year**, it is measured against your target so far.
- In **Quarter**, press your name to see planned and won figures **By
  customer** and **By brand**.
- An Opportunity past Order with no PO date is not counted in **PO
  received**. A note tells you how many there are.

**Pipeline** shows your open Opportunities: their total value, and the
**Weighted Forecast**, which adjusts each value by its chance of winning.
Use the drop-down to see them by Stage, Product, Brand and so on.

### Work a marketing lead
**Marketing Lead Queue** lists leads assigned to you.
- **Convert** opens the New Opportunity form with the lead's details in a
  green box.
- **Discard** asks for a **Reason**. Type why the lead won't be followed
  up; you can't leave it empty.

---

## A3. Area Manager and SBU Manager

Everything in A2, plus:

### Approve or reject your team's plans
1. Open **Target & Coverage Planning** → **Needs Your Approval**. The
   number in brackets is how many plans are waiting for the period on
   screen. A line below the list says if more are waiting in other periods.
2. Press the arrow beside a name to see the customers, visits, amounts and
   objectives, and the split by brand.
3. **Approve** or **Reject**. Both let you add a **Note (optional)**, which
   the person sees beside the plan's status. When you reject, say what to
   change.

- **Revised** marks a plan that was changed after it was sent. Open the row
  to read why. If an earlier version was approved, its amount shows beside
  the new one, in orange if the new amount is lower.
- If the plan changed after you opened the screen, your decision isn't
  saved and a message says so. Check the latest version and decide again.
- A rejected plan counts as nothing until it is sent again and is waiting
  or approved.

### See the team's plans
**Target & Coverage Planning** → **Team Plans** lists everyone under you,
each person below their manager.
- **Quarterly** shows each person's customers, amount, target and status.
  Press the arrow to open a plan. The line at the top gives the total and
  how many haven't submitted.
- **Annual** shows each person's four quarters and their total.
- You can see that someone has a draft, but not what is in it.
- **The total counts each amount once.** A manager's plan already includes
  their team, so the plans of people under that manager show "included in
  …'s figure" and aren't added again.
- **Figure: not sent yet** means a manager hasn't sent their plan. Their
  people's plans are listed below their name.
- **Needs Brand Split** marks an older plan with no split by brand. Its
  owner should **Revise** it.

### Divide your target among your team
Give each person who reports to you a target for each brand.
1. **Target & Coverage Planning** → **Quarterly** → **Team Targets**.
2. **Set target** (or **Change**) next to a person.
3. Type an amount in ₹ Lakhs for each brand. The line under each box shows
   how much of that brand is left to pass on. The person's total is added
   up for you.
4. **Save**. The person gets a notification.

- You don't have to pass on everything. A line shows what isn't passed on
  yet: include that amount in your own target plan.
- You can't set your own target. If yours isn't set, or isn't split by
  brand, a message asks you to get your manager to set it first.
- **Remove** takes a person's target away and tells them.
- **Annual** shows the year's targets but you can't change them there.
- An SBU Manager also sees the **SBU Target**: the total of the SBU's brand
  targets, which can't be typed here.

### Watch the team
**Insights Dashboard** has two extra tabs for you:
- **Team Activity**: how many activities each person logged in the last 30
  days.
- **Overdue**: each person's overdue next actions, and their Opportunities
  past the closing date with their value. Press a red figure to open that
  person's list in My Work.

**Target vs Actuals** lists your people. Your own **Won (paid)** is your
whole team's, with your own share beside it.

**Daily Activity Report** shows any day's activity, for **All Team
Members** or one person.

### Check one person's work
**My Work** → **Showing** → pick a person. You see their lists but can't
close or log anything for them. Choose **Me** to go back to your own. You
can also press a person's red figure in **Insights Dashboard** →
**Overdue**; **Back to Insights** takes you back.

### Approve a Fast-Track
You get a notification when someone names you under **Approved By**.
Nothing waits for you; the notification is for your awareness.

### Write a note to someone in your team
**+ Log** → Type **Manager Note** → **This Note Is For** (the person). Tick
**Urgent — notify immediately** to pop it up on their screen.

### Team marketing leads
**Marketing Lead Queue** also shows **Team Marketing Leads**. **Reassign**
passes a lead to someone else; only managers, Admin and GM see it.

---

## A4. Admin and General Manager

Your menu has everything in A2, plus **Margin Report** under **REPORTS** and
the **ADMINISTRATION** group. For you, Product Catalog moves from its usual
place into that group.

### Set brand targets
**Brand Target Tracking** → pick the year (◀ ▶) and the SBU.
1. **Seasonal pattern for** the year: how the SBU's year is shared across
   **Jan–Mar**, **Apr–Jun**, **Jul–Sep** and **Oct–Dec** (adding up to
   100 %) → **Save pattern**. Set it before entering brand targets for that
   year.
2. **Set target** (or **Revise**) next to a brand → **Year starts in**
   (January, April, July or October; can't be changed once the brand has a
   yearly figure) → **Brand's own yearly figure (₹ Lakhs)** → **Stretch
   (%)** (the stretched target shows below it) → tick **This brand has its
   own seasonal pattern** only if it differs → **Save**. The first time
   you save a brand, the app asks "Set this brand's year start to
   <month>?" because, once saved, it can't be changed: choose **Save**,
   or **Go back** to change the month.
- The stretched target is spread over the brand's four quarters and saved
  as its quarterly targets. Open a brand (▸) to see each quarter's
  **Target**, **Brands Billing to Cabio**, **Team committed** (from plans
  waiting for approval or approved), **Gap** and **Won (paid)**.
- **Change** next to a quarter sets that quarter's target by hand. It is
  marked "changed by hand" and keeps that figure when the yearly figure,
  stretch or pattern changes. The other quarters are not adjusted.
- Changing a figure, stretch or pattern later changes only the quarter in
  progress and later ones, except a quarter changed by hand; quarters
  already ended keep their targets.
  Changing the SBU's pattern also changes every brand that follows it.
- The SBU's target for a quarter is the total of its brands' targets; it
  can't be typed. Target vs Actuals measures the SBU's Won against it.

### Divide the SBU target
The SBU's target is the total of its brand targets, so set those first (see
"Set brand targets").
1. **Target & Coverage Planning** → pick the **SBU** at the top →
   **Quarterly** → **Team Targets**.
2. **SBU Target** shows the amount to divide.
3. Under **Team Targets**, press **Set target** (or **Change**) next to each
   person at the top of the SBU, type an amount for each brand, and
   **Save**. The line under each box shows what is left to pass on.

- Those people then divide their own targets among their teams.
- **General Manager:** you have no target of your own. **My Targets** shows
  the SBU's target. Include in your own plan whatever you don't pass on.
  Once all of it is passed on, your plan shows "Nothing to plan — full
  target passed on".
- **Admin** has no targets or plans, so **My Targets** and **My Plans**
  don't appear.

### Create an Opportunity for either SBU
In the New Opportunity form you must choose the **SBU**. Other roles always
create in their own SBU.

### Change products on a Won or Lost Opportunity
Open the Opportunity → **Products**, change the lines and save. The app asks
**Who asked for this change, and why?** and saves your answer as a Note on
the **Activity** tab. The Opportunity's value changes too, and so do the
Margin Report's figures if it is Won.

### Manage users
**User Directory** → **Add User**: **Supabase User UUID** (from the
Supabase sign-in dashboard), **Display Name**, **Role**, **SBU**, zones
(**+ Add another zone**) and **Manager** → **Create**. Press a person to
change their details.
- Admin, General Manager and Marketing User have no SBU, so the box doesn't
  appear for them.
- Before you change a person's SBU, reassign their open Opportunities to
  someone in the old SBU. The app doesn't check this for you.

**Deactivate** (🚫) stops a person signing in and being picked for new
work. It doesn't move what they already have, so hand that over first. The
pop-up counts their open work and has a **Hand over work…** button.
**Show Inactive** lists deactivated people; ↩️ brings one back.

### Hand over a person's work
Use this when someone is leaving, or when their work should go to a
colleague.
1. **User Directory** → **Hand over work** (📤) on the person's row.
2. **Hand over to**: pick who takes it.
3. Untick anything that should stay: open Opportunities, open projects
   (both move with their next actions) or open marketing leads.
4. **Customer-level next actions**, the ones with no Opportunity or
   project: **All**, **Only overdue**, **Only not yet due** or **None**.
5. Check the blue box, which lists what will move, then **Move**.

- Everything moves together, or nothing does. There is no undo button.
- Past visits and calls, Won and Lost Opportunities, completed projects,
  split shares and targets stay with the person.
- Both people must be in the same SBU. A General Manager or Admin can take
  work from either SBU. A Marketing User can't take any.
- If the receiver already had an open next action at the same place, they
  now have two there. The app lists those places at the end.
- The receiver gets one notification. Pressing it opens **What was handed
  to you**.

### Manage zones
**Territory Map** → **Add Zone** or, on a zone, **Add child zone**, **Edit
zone**, **Deactivate**. The app updates who can see what by itself when you
add or move a zone. Press **Refresh Territory Visibility** only if someone
can't see customers in a zone they hold.

### Rate customers
**Rate Customers** → set each customer's **Business Potential** (High,
Medium, Low, or Not rated) and **Why this rating?**. The notes are visible
only to Admin and GM.

### Maintain the product catalogue
1. **Product Catalog** → **+ Add**.
2. Fill SBU, Brand, Model, Category (set from the model), Product Type (New
   Equipment, Refurbished, Accessory) and Description. If a brand, model or
   category isn't listed, add it there with **+ Add new brand**, **+ Add
   new model** or **+ Add new category**.
3. Prices: **Full price**, **Rep's lowest**, **Area Manager's lowest**,
   **CEO's lowest** and **Cost**.
   - Fill all three lowest prices or none. They need the Full price.
   - Each must be equal to or below the one before it, in the order above.
4. Save.

- Open a product to **Edit** it or add **Collateral Links** (brochure,
  video, image).
- **Deactivate** stops a product being picked for new Opportunity lines and
  marketing leads. The pop-up shows how many open Opportunities and waiting
  marketing leads use it; those carry on as before.
- **Show inactive** lists deactivated products; **Reactivate** brings one
  back, unless another active product has the same model.

**Who sees which price**, on the product's own page:

| Role | Sees |
|---|---|
| Admin, General Manager | All prices and the cost (full price and cost also on the list) |
| SBU Manager | Full price and the Area Manager's lowest |
| Area Manager | Full price and their own lowest |
| Sales Staff | Full price and their own lowest |

### Check who changed what
**Audit Log** → filter by table (**All Tables**), by **What happened**
(Added, Changed or Removed) and by date (**From** / **To**). Each entry
shows who made the change.

---

## A5. Marketing User

Your only screen is **Marketing Leads**. It lists the leads you have
entered.

### Add a lead
1. **+ New Marketing Lead**.
2. Pick the **Account**. If the customer isn't listed, leave it blank and
   describe them in the **Note**.
3. Pick the **SBU** and **Lead Source**. **Event Name** appears when the
   source is a conference.
4. **Note**: what the customer said they are interested in. Add **Product
   (if known)**.
5. **Assign To**: the person who will follow it up. The list shows people
   in the SBU you picked.
6. **Create**. They get a notification, and the lead appears in their
   Marketing Lead Queue.

### Follow your leads
Each lead shows where it has reached, with the date and time:
- **NEW**: not opened yet.
- **SEEN**: the person it is assigned to has seen it.
- **CONVERTED**: it is now an Opportunity. The lead shows who converted it.
- **DISCARDED**: it won't be followed up. The lead shows who discarded it
  and the reason.

Use the **Comments** on a lead to ask or answer questions.

---

# Part B — Screen by screen

Each screen in menu order: what it is for and what you can do there.
Part A has the step-by-step instructions.

## My Work

Your own Opportunities, next actions and planned customers in one place.
Everyone except Marketing Users has it. Four tabs:
- **Summary**: one box per list, with its count. The Opportunity boxes also
  show the value. One Opportunity can be in more than one box, so don't add
  them up.
- **My Customers**: customers on your approved plan for this quarter, with
  **Planned visits**, **Last visit** (your own) and **Next action due**. It
  stays empty until your plan is approved. **Behind plan** means your last
  visit was longer ago than the plan allows: Weekly 7 days, Bi-weekly 14,
  Monthly 31, Quarterly 92. With no visit yet, days count from the start of
  the quarter. **As needed** is never behind.
- **My Opportunities**: pick a **List**:
  - **All**: the Active and On Hold Opportunities you own. The other lists
    show Active ones only.
  - **High Priority**: past the Demo stage, marked High Priority by hand,
    or with a 70 % or higher chance.
  - **70%+**: a 70 % or higher chance.
  - **Closing date passed**: the expected closing date is before today.
  - **Not visited in 30 days**: nobody has logged a visit, call, meeting or
    email on it for 30 days or more. You can change the number of days.
- **My Next Actions**: **All**, **Overdue**, **Due this week** (from
  tomorrow to Sunday) or **Due later**. Anything due today is already in
  **Overdue**.

A visit, call, meeting or email counts as a visit; a Note doesn't.

## Account Management

Your list of customers and projects. Two tabs:
- **Customers**: every customer you can see. Search by name, or pick a
  **Zone**. Press a customer to open its page. **+ Add** adds a new
  customer.
- **Projects**: tenders and building projects at customers. Search by
  project or customer. **+ Add** creates one (Name, Account, Status, Owner,
  optional Bid Submission Date). Open a project to see its **Overview**,
  **Opportunities** (**+ Add** creates one), **Activity** and **Next
  Actions**.

## A customer's page (Customer 360)

Everything about one customer. At the top: name, zone, payment behaviour,
Business Potential, and counts of stakeholders, projects and
Opportunities.

**Tabs:**
- **Overview**: the customer's details, its parent group and branches.
  **Edit** changes name, zone, parent, payment behaviour and customer
  type. If the new name looks like a customer already in the directory,
  press **Use this one instead**, or **Change Anyway** if it really is a
  different customer. (Business Potential is set by Admin or GM on Rate
  Customers.)
- **Activity**: everything logged at this customer. **+ Log** adds an
  entry, **↻ Refresh** reloads the list; you can comment on any entry.
- **Next Actions**: open next actions at this customer. Close your own with
  **Mark to complete**.
- **Stakeholders**: the customer's contacts, with designation, phone,
  email, NPS score (-100 to 100) and sentiment (Promoter, Neutral,
  Detractor). **+ Add** adds a contact (tick **Different WhatsApp
  number?** only if it isn't their phone number); **N Opportunities**
  shows which Opportunities the contact is linked to.
- **Projects**: the customer's projects. **+ Add** creates one.
- **Opportunities**: Active Opportunities by default; **Show All** also
  shows On Hold, Won and Lost. A red **Reactivation Overdue** tag means an
  On Hold Opportunity has passed its date to restart. **+ Add** creates
  one for this customer.
- **Installed Base**: equipment already at the customer, ours or a
  competitor's (tick **Competitor Equipment** and type its name). Useful
  for upgrade and service leads.

## Opportunity Pipeline

All Opportunities you can see, one column per stage. Won, Lost and On
Hold Opportunities show here too, not only Active ones. The stage names
along the top jump to that column (useful on a phone).
- **Kanban** (columns by stage) or **List** (one row each): switch at
  the top right.
- High Priority Opportunities come first, then the ones with the highest
  chance of winning.
- Search by Opportunity or customer; filter by owner (former staff are
  under **Inactive Owners**) and zone.
- Each card shows the customer, status, value, owner, and the **High
  Priority** and **Reactivation Overdue** badges.
- When you arrive from a report, a **Showing: …** line says what is
  filtered. **Clear filter** shows everything; the back arrow returns to
  the report.

## Opportunity page

Everything about one Opportunity. Open it from Opportunity Pipeline, a
customer's Opportunities tab or a report.

**At the top:** Stage and Status, **Win Prob** (the chance of winning),
**Value**, **Owner**, and the **High Priority** and **Reactivation
Overdue** badges when they apply. A yellow notice means the chance is
50 % or more but there is no closing date — add one in **Edit**.

**Tabs:**
- **Overview**: the details. **Edit** changes stage, status and dates (see
  Part A).
- **Activity**: everything logged for this Opportunity. **+ Log** adds an
  entry; you can comment on any entry.
- **Next Actions**: everyone's next actions on this Opportunity. Close your
  own with **Mark to complete**.
- **Products**: what is being sold. Saving products updates the Value
  automatically. Buyback (trade-in) lines reduce the total. Once Won or
  Lost, only Admin and GM can change them.
- **Splits**: colleagues who share the credit; the percentages must add up
  to 100 %. Once Won, only the GM can change it; once Lost, nobody can.
- **Stakeholders**: the customer contacts involved in this Opportunity.
  Add new contacts on the customer's page first.
- **Documents**: PO copies, quotes and photos (PNG, JPEG or PDF, up to
  4 MB). Deleting a file asks **Delete this file?** first; it can't be
  undone.

## Marketing Lead Queue

Leads the marketing team has assigned to you. **Convert** turns a lead into
an Opportunity; **Discard** needs a reason. Each lead has a **Comments**
thread with the marketing team. Managers, Admin and GM also see **Team
Marketing Leads** and **Reassign**, which passes a lead to someone else.

## Next Actions

Your to-do list. **Pending** shows open tasks, **Completed** the finished
ones; **Due from** / **Due to** narrow the dates.
- Each task shows **Overdue** (due on an earlier day), or **Due** with
  its date, plus the customer, Opportunity, owner and who logged it.
- **Mark to complete** asks what was done (see Part A).

## Insights Dashboard

How you, or your team, are doing. Two tabs for everyone, and two more for
managers, Admin and GM.
- **Target vs Actuals**: targets against sales, for a **Quarter** or a
  **Year**. **PO received** is Opportunities whose PO is dated in the
  period; **Won (paid)** is those Won in it.
  - In **Quarter**, a person's **Won %** is of their plan. The shaded rows
    for the company, SBU or team are of the target.
  - In **Quarter**, press a name to see that person's figures by customer
    and by brand.
  - In **Year**, everything is of the target so far. The year runs April to
    March. In 2026-27, counting starts from Oct–Dec 2026, when targets
    began.
  - Managers see their people listed under them. A manager's Won is the
    whole team's, with their own share beside it. Admin and GM also see a
    **Company** row.
- **Pipeline**: **Active Pipeline Value** and **Weighted Forecast** (value
  adjusted by chance), by Stage, Rep, SBU, Zone, Product or Brand. To see
  the Opportunities behind a figure, use **Pipeline Report** under
  **REPORTS**.
- **Team Activity** (managers): how many activities each person logged in
  the last 30 days.
- **Overdue** (managers): each person's overdue next actions, and their
  Opportunities past the closing date with their value. Sort by **Most
  overdue first** or **Name A–Z**. Press a red figure to open that person's
  My Work.

## Target & Coverage Planning

Targets, and the plans to reach them: which customers each person will
cover and how much they expect to bring in.
- **Quarterly** shows one quarter, named by its months (**Oct–Dec 2026**).
  **Annual** shows the year's four quarters. The arrows change the period.
- Admin and GM pick the **SBU** at the top.

**Tabs.** Sales staff see My Targets and My Plans. Managers and GM see all
five. Admin sees all except those two.
- **Needs Your Approval**: plans waiting for your decision.
- **My Targets**: your target, set by the person you report to, with its
  split by brand. For GM, it shows the SBU's target.
- **My Plans**: your plan and its status: Not started, Draft, Pending
  Approval, Approved or Rejected. The GM plans only what isn't passed on.
- **Team Targets**: divide your target among the people who report to you.
  An Area Manager sees it only if someone reports to them. Admin, GM and
  the SBU Manager also see the **SBU Target** here.
- **Team Plans**: every plan under you, with the total.

## Product Catalog

All products, by SBU, brand and model, with type (New Equipment,
Refurbished, Accessory) and links to brochures, videos and images. Search
by product, brand or SBU. Open a product to see the prices for your role
(see A4). Only Admin and GM can add, change or deactivate products.

## Reports

In most reports you can press a figure to see the Opportunities behind it.
In zone views, a zone's figures include the zones under it.
- **Daily Activity Report**: what was logged on a chosen day, for **All
  Team Members** or one person.
- **Stagnant Opportunities**: Active Opportunities with no visit, call,
  meeting or email for the number of days in **Not visited for (days)**. It
  starts at 30; type another number to change it. If you see more than one
  person's Opportunities, you can also filter by **Rep**.
- **Customer with No Activity**: customers in your zones that nobody in your
  SBU has contacted for 90 days or more (**Gone quiet**), or ever (**Never
  contacted**), with who logged the last contact. For Admin and GM, contact
  by either SBU counts.
- **Opportunities On Hold**: everything On Hold, with reason, reactivation
  date and days on hold.
- **Product Performance**: by product, brand or SBU — quantity sold,
  revenue and average price from Won Opportunities, plus counts of all,
  Won and Lost Opportunities.
- **Pipeline Report**: the same figures as Insights → Pipeline (Active
  Opportunities only). Press a bar to see its Opportunities.
- **Sales Report**: **Revenue Won**, **Opportunities Won**, **Win Rate**
  and **Avg Opportunity Size** for **This Month**, **This Quarter** or **All
  Time**, by Rep, Zone, SBU, Product or Brand.
- **Sales Loss Report**: why Opportunities were lost, and to whom.
  - Choose **Period** (by closed date), **Zone** or **Loss Reason**. Admin
    and GM can also choose **SBU**. **Owner** appears if you see more than
    one person's Opportunities. On a phone some choices are behind
    **Filters**.
  - **Summary**: **By Loss Reason** and **By Competitor**, with the number
    of Opportunities and their value. Press a row to open **Details** with
    only those Opportunities.
  - **Details**: the Lost Opportunities. Press one to open it. If you came
    from a row, a tag shows what is picked; press its **×**, or either tab,
    to see all again.
  - "—" means there is no value to show.
- **Margin Report** (Admin and GM): for Won Opportunities, what was sold,
  its cost and the margin, by Product, Brand, SBU, Zone or Rep. Products
  with no cost entered are listed separately and not counted in the margin.

## Administration (Admin and GM)

- **User Directory**: add, edit, deactivate and reactivate users; set
  role, SBU, zones and manager; hand over a person's work.
- **Territory Map**: zones and their parents; add, edit or deactivate a
  zone. **Refresh Territory Visibility** is rarely needed (see Manage zones).
- **Audit Log**: who added, changed or removed what, and when.
- **Rate Customers**: set each customer's Business Potential (High,
  Medium, Low) with a reason.
- **Brand Target Tracking**: by calendar year — the SBU's seasonal
  pattern, and each brand's own yearly figure, stretch and stretched
  target, with its four quarters: target, the brand's billing to Cabio,
  what the team has committed in plans, the gap, and what is Won (paid).

See A4 for the steps.

---

# Part C — Rules the app enforces

## Stages, in order
Lead → Qualified → Demo → Clinical Evaluation → Negotiation → Order →
Delivery & Installation → Payment Pending.

You can create an Opportunity at any stage, as long as everything the
earlier stages need is filled in.

| Moving to | Needs |
|---|---|
| Qualified and above | Lead Source, Indicative Value and at least one product |
| Demo and above | Demo date — unless Lead Source is REPEAT_ORDER or it is fast-tracked |
| Negotiation and above | Expected Closure Date — unless REPEAT_ORDER or fast-tracked |
| Delivery & Installation and above | PO Number and PO Date (not in the future) |
| Payment Pending | Nothing extra |
| Won | Saved at Payment Pending first; PO Number, PO Date, products; full payment confirmed |

## Statuses
- **Active**: every new Opportunity starts here.
- **On Hold**: reason and a future reactivation date.
- **Lost**: reason; competitor name if a competitor won (competing product
  optional).
- **Won**: see the table.
- Won and Lost are final. Won can't be chosen when creating an Opportunity.
- Every stage or status change needs a reason.

## Win Probability
- Starts at the stage's usual figure.
- You may type your own (0–100). A stage change keeps your own figure and
  moves only the usual one.
- 50 % or more before Negotiation needs an Expected Closure Date.

## Ownership
- An Opportunity's SBU is set when it is created and never changes.
- Products must belong to the Opportunity's SBU.
- A Marketing User can't own an Opportunity.
- Sales Staff and managers can pick an owner only from their own SBU and
  team. General Manager and Admin can pick anyone, in either SBU.

## Splits
- The percentages must add up to 100 %.
- New participants must be in the Opportunity's SBU. Admin and GM may also
  add themselves. A Marketing User can't be added.
- While the Opportunity is open, its owner, the owner's managers, Admin and
  GM can change the split. Once Won, only the GM can. Once Lost, nobody can.

## Next actions
- Every Visit, Call, Email, Meeting and Note needs a next action.
- You can't log one while you have an open next action at the same place
  (the same Opportunity, project or customer). Close that one instead.

## PO Date
- From Delivery & Installation onwards, and once Won, PO Date can be
  corrected but not removed.
