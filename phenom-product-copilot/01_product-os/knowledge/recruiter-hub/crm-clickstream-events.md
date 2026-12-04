# CRM clickstream event catalog (`CRM_EVENTS`)

Source: `CID.RAW_SCHEMA.BEACON_CLICK_STREAM_DATA`, filter `PHENOM_REFNUM = 'CRM_EVENTS'`, Phenom emails excluded. Snapshot of one weekday (2026-12-02): 7.5M events, about 14,700 users, 200 categories.
How to read it: `CATEGORY` is the module or feature, `TYPE` is the event name. Count an action with both (`TYPE` + `CATEGORY`), because the same `TYPE` appears in several modules (for example `Forward Profile` under *Forward candidate profile*, *Review Candidates* and *Transaction emails*).
Re-run the snapshot with the query at the end before relying on a number; event names change with releases.

What the events do **not** carry: a candidate ID. `UID` is a per-user browser ID (one per recruiter email), not the candidate. `JOB_ID` is filled only where the column shows it. `DATA_JSON` is empty for core events; only newer AI and Interview Intelligence events fill it (with `candidateId`, `jobId`, `meetingId`).

## 1. User actions (business events)

Sorted by volume. "% with JOB_ID" tells you whether the event can be tied to a job.

| Category | Events/day | Users/day | Types | % with JOB_ID | Example event types (TYPE) |
|---|---:|---:|---:|---:|---|
| Spotlights | 1,342,015 | 11,816 | 17 | 2 | Reset filters, Clicked on create spotlight, Updated existing spotlight, Changed spotlight visibility, Navigate to a spotlight via empty state, On load spotlights |
| Candidate | 931,718 | 11,348 | 10 | 0 | Change tab to Screening, Change tab to Evaluation, Candidate Details, Profile Viewed, Change tab to Assessment, Change tab to summary |
| Invite For Interview Flow | 800,293 | 4,115 | 140 | 0 | Click Use Existing Interview Template, Select template, Radio Schedule Within Days, Search Message Template Version, Select Message Template Version, Click Previous Slots For Slot Preferences |
| (null) | 562,364 | 14,735 | 24 | 0 |  |
| Recent Activity | 461,247 | 12,976 | 1 | 30 | On Page Load |
| Candidate Profile Page Attachments Module | 229,840 | 6,254 | 4 | 0 | View Attachments, Open Attachement Preview, Download Attachments, Download All Attachments |
| Fit Score | 158,033 | 7,281 | 5 | 98 | Fit Score Feedback - thumb up, Fit Score Feedback - thumb down, Fit Score Feedback, Get Matching Skills, Open Detailed Fit Score |
| Global Search | 153,395 | 9,099 | 18 | 16 | Search All Results, Click My Jobs Shortcut, Click My Lists Shortcut, Clicked on Suggested Job Detail, Clicked on Suggested Employee Profile, Search Candidates |
| Bulk Status Change | 114,846 | 2,069 | 2 | 90 | Cancel Bulk Status Change, Apply Bulk Status Change |
| Import CSV | 111,434 | 88 | 2 | 1 | Candidate Created Successfully, Candidate Update Successfully |
| Active Lead | 102,091 | 7,677 | 2 | 79 | Open lead detail panel, Open Candidate Profile Page |
| Hiring Status | 100,555 | 5,347 | 2 | 100 | Change Hiring Status, Hiring Status Changed |
| SMS Inbox | 93,562 | 1,765 | 26 | 0 | On lazy scroll load more candidates, All Conversation Tab, archived Conversation Tab, Archived Conversation Tab, On inner search new conversations, Open Send SMS Popup |
| Edit Interview | 80,084 | 1,592 | 117 | 0 | Event Time Changed, Select Date, Click Save Interview And Goto Time Config Screen, Interview Title Input, Select Interviewer Timezone, Add reminder button click |
| Candidate Talent Signal | 72,397 | 6,923 | 17 | 0 | Clicked on Watchlisted Company, Past Applicant, Alumni, Connections, Hopper, Add to my watchlist |
| Metrics | 55,642 | 12,898 | 12 | 0 | Clicked on My Jobs, Clicked on My Applicants, Clicked on My Leads, Clicked on SMS Campaigns, Clicked on My Projects, Clicked on My Lists |
| Advanced filter v2 | 53,744 | 2,084 | 7 | 0 |  |
| Switch Persona | 49,571 | 12,928 | 1 | 0 | Clicked on switch Persona option |
| Notes | 47,003 | 2,996 | 13 | 1 | Close Delete Note Popup, Click on Delete Note Popup, Click on All Notes, Edit Note, Delete Note, Click on Edit Note Popup |
| Discovery | 45,362 | 11,907 | 1 | 0 | Action Get Job Recommendation List |
| Change tab | 44,673 | 4,719 | 2 | 100 | Change to applicants tab, Change to leads tab |
| Create New Event | 44,290 | 1,420 | 3 | 0 | Preview Event, Open Create New Event Page, Search |
| Job Detail Panel | 41,748 | 5,678 | 5 | 97 | Open job detail page, Toggle Active Tab, Click on leads, Click on Applicants, Click on Incomplete applicants |
| Omnichannel Inbox | 36,992 | 1,450 | 1 | 0 | On tab change |
| Internal Search | 34,034 | 3,472 | 1 | 0 | Search |
| Tags | 32,579 | 465 | 6 | 1 | Cancel Add Tag Popup, Open Add Tag Popup, Delete Tag, Open Remove Tag Popup, Add Tag, Added Tag successful |
| Feature All Interviews | 31,409 | 1,118 | 96 | 0 | Proposed Slots Select Day, Clicked on a spotlight, Search Term, Click Request Row, Click Edit Interview, Add Email From Dropdown |
| Lists | 21,414 | 1,013 | 36 | 0 | Open Add Candidates to Static List Popup, Cancel Create List Popup, Save export const List, Action Load Save Lists, Save Static List, Add Candidates to Static List |
| Search hiring status from the dropdown | 20,779 | 378 | 0 | 0 |  |
| Invite For Group Interview | 19,535 | 3,116 | 2 | 0 | Click On Invite For Group Interview, Click Edit Interview |
| Candidate Detail Side Panel | 19,491 | 1,023 | 3 | 0 | View Attachments, On click close lead panel at right side, On click open lead panel at right side |
| Feature My Interviews | 18,462 | 1,124 | 139 | 0 | Close Escalation Reason Popup, Open Job From Meeting Details, Send Email, Click Edit Interview For Single Escalation, Proposed Slots Select Day, Cancel Request For Single Escalation |
| change tab | 18,102 | 3,362 | 5 | 100 | Change to job details tab, Change to job assessments tab, Change to job analytics tab, Change to job description page, Change to AI Discovery tab |
| Advanced Search v2 | 17,685 | 474 | 10 | 0 | Applied filters, Reset filters, Input Value Entered/Selected, Toggle Filter Visibility, Clicked on create spotlight, Change selected option |
| Feature X+ / Hiring status change | 16,906 | 2,380 | 8 | 0 | Hiring status changed; event raised to Bridge, Generated email sent, Opted Never show again for Personalized email, Generate email from GAIL Service, Opted Yes for personalized email, Opted No for Personalized email |
| OnDemand Video Assessment | 16,768 | 1,646 | 9 | 92 | Click on Invite to Video Assessment, Click on Forward Assessment, Invite to Video Assessment, Forward Video Assessment, Click on Video Assessments page, Click on Add Evaluation |
| Transaction emails | 16,277 | 3,172 | 5 | 0 | Open Send Email Page, Cancel Forward Profile Popup, Send Email, Open Forward Profile Popup, Open Send Email Popup |
| Review Candidates | 15,719 | 3,217 | 3 | 34 | Forward Profile, Send Email, Cancel Send Email Popup |
| Templates | 15,473 | 1,428 | 56 | 0 | Select Category Filter, Clear Search Term, Select template, Add New Message Template Version, Open edit sms template popup, Close Create New Sms Template Popup |
| Scheduling Home | 12,407 | 862 | 68 | 0 | Click Request Row, Click Toggle Activities Side Panel, Send Email, Send Email Button Click, View Request Details, Open Search Drop Down |
| Create Job using Requisition template | 12,076 | 93 | 2 | 2 | Open create job with Requisition template, Successful creation of job using Requisition template |
| INLINE_EMAIL_GENERATION | 11,661 | 463 | 9 | 0 | generate, change tone, fix spelling & grammar, delete, translate, regenerate |
| Accessing Candidate Profile | 11,603 | 63 | 2 | 0 | Searching for Workday Candidate profile-UnSuccessful, Searching for Workday Candidate profile-Successful |
| Job Specific resume for candidate | 10,536 | 339 | 1 | 0 | View Attachments |
| Create New Candidate | 10,203 | 1,269 | 6 | 0 | Open Create Candidate Popup, Update Candidate Successful, Client specific locales, Client Specific Locales, Cancel Create Candidate Popup, Create Candidate Successful |
| Export Leads | 10,007 | 346 | 8 | 4 | Offer fields fetched successfully for candidate export, Remove fields from export for candidates, Open Export Data Popup, Open Export Data Confirmation Popup, Cancel Export Data Popup, Export data successful |
| Assign Job To Candidates | 9,877 | 1,728 | 2 | 92 | Cancel Assign To, Assigned job to candidate |
| Sort by column | 8,491 | 1,653 | 101 | 88 |  |
| Cancel Interview | 8,391 | 791 | 9 | 0 | Select Cancellation Reason, Select Request To Cancel, Go To Cancel Interview List, Discard The Cancelation, Cancel Interview, Select Custom Cancelation Reason |
| Copy email to clipboard | 7,744 | 1,474 | 0 | 0 |  |
| Scheduling Calendar | 7,335 | 98 | 49 | 0 | Close Meeting Details Side Panel, Open Interview Details Popup, Click On Event, Update Schedule, Select Timezone, Copy Phone Number |
| Event Detail | 7,166 | 487 | 9 | 0 | Event Details Loaded, Change tab to Video Assessments, Change tab to Analytics, Open Event Detail Page, Change tab to associated jobs, Change tab to Details |
| Send SMS | 6,998 | 1,132 | 3 | 0 | Open Send SMS Popup, Close Send Sms Popup, Open Schedule SMS Dialog |
| Notification feature | 6,678 | 1,255 | 16 | 0 | Mark all notifications as read, Saved Notification Settings, View job AI Discovery from notifications, View Notifications, Open candidate evaluation popup, View job from notifications |
| Feature To Get Linked Application Fields | 6,172 | 301 | 2 | 0 | Action Open Linked Application Fields, Action Get Linked Application Fields |
| Notes Preview | 6,044 | 1,589 | 1 | 0 | Open Notes Preview Dialog |
| FEATURE_OMNICHANNEL_INBOX_SMS | 5,932 | 879 | 1 | 0 | Send SMS |
| Attachments | 5,899 | 835 | 3 | 0 | Open Add Attachments Popup, Add Attachments, Delete Attachments |
| SMS | 5,862 | 1,023 | 3 | 0 | Phone number selected from the dropdown in Send SMS Dialog, Send SMS, Close Send Sms Popup |
| Campaigns | 5,821 | 319 | 26 | 0 | Preview Campaign Template, Create Always-On Drip Campaign, Click On Back In Campaign, View Campaign Summary, Edit campaign section create-list, Campaign Schedule |
| Activity | 5,149 | 1,205 | 27 | 0 | Show My Activity, Chatbot Conversations, Show All Activity, ACTION_OPEN_SCHEDULED_EMAIL_DELETE_CONFIRM_DIALOG, fastTrack, Whatsapp |
| Tags in profile page | 5,105 | 318 | 3 | 0 | Added Tag successful, Editing Tags in Profile page, Delete Tag |
| Send Email Dialog | 5,016 | 1,061 | 2 | 0 | Add Signature in the Send Email Dialog, Send Email to Candidate |
| Assign To | 5,016 | 1,210 | 1 | 0 | Assign To Job Popup |
| Bulk Invite For Group Interview of candidates | 4,871 | 1,428 | 2 | 100 | Click Edit Interview, Click On Invite For Group Interview |
| Edit Scheduling Link | 4,560 | 153 | 60 | 0 | Select Job, Select Purpose, Step Up SLA, Uploaded file to s3 bucket, Click Cancel Close On Popup, Select Count |
| Candidate Rediscover | 4,393 | 95 | 2 | 100 | add to job, dismiss |
| Active Job | 4,361 | 1,584 | 1 | 0 | Click on job row |
| Forward candidate profile | 4,355 | 1,159 | 1 | 0 | Forward Profile |
| Scheduling Candidate Meeting Dashboard | 3,794 | 612 | 31 | 0 | Open Candidate From Meeting Details, Join Interview, II Review Meeting, Reschedule Interview, Click View Recording, Select Job |
| Job team | 3,489 | 494 | 3 | 33 | Update job team success, Open update job team popup, Unassign Job for Me Action |
| Scheduling Templates Cc Options | 3,465 | 232 | 8 | 0 | Click Cc Requester, Click Delete Cc Others Emails, Click In Dropdown Cc Others Emails Out Of List, Click Cc Hiring Manager, Click Cc Recruiter, Click Input Cc Others Emails |
| Filter Events | 3,435 | 331 | 13 | 0 |  |
| Create Template | 3,434 | 326 | 3 | 0 | Edit Widget, Drag and Drop Widget, Delete Widget |
| Stage change | 3,404 | 357 | 1 | 0 | Apply stage change |
| Offer Operations Fields | 3,381 | 298 | 13 | 63 | Select Template through Dropdown, Click Edit Button, Validation Failure_approvalWorkflowApprovers, Click Previous Button, Click No Cancel Button, Failed to update Offer |
| Create Scheduling Link | 3,297 | 83 | 70 | 0 | Search Term, Select Meeting Type Phone, Select SLA From Dropdown, Create Scheduling Calendar Event, Toggle Event Recurrence, Click Open Date Picker |
| Sorting Column | 2,932 | 649 | 56 | 0 |  |
| Send Bulk SMS | 2,930 | 266 | 8 | 20 | Send Bulk SMS success, Search by keyword, Select sms template, Open Schedule SMS Dialog, Send Bulk SMS failed, Remove Candidate for bulk sms |
| Events | 2,903 | 178 | 13 | 0 | Event Jobs, Share By Email, Share By email, Add Candidate to Event, Edit Event, Share By link |
| Projects | 2,854 | 557 | 19 | 0 | Edit Project - Attachments, Create New Project, View tab - kandidaten, View tab - Settings, Edit Project - Team, View tab - Intelligent Sourcing |
| Scheduling | 2,800 | 933 | 3 | 90 | Click Interviews Tab Under Job, Create Scheduling Link, Go To Calendar Page |
| Add Candidates | 2,679 | 479 | 3 | 0 | Create New Lead, Open Create New Lead Page, Add From System |
| FEATURE_CANDIDATE_LINKEDIN_CANDIDATE_PROFILE_WIDGET | 2,673 | 236 | 7 | 0 | Synced Candidate to LinkedIn, ACTION_CLICK_ON_CLOSE_ICON, Candidate Linked Successfully, LinkedIn Client Id fetched Successfully, Candidate UnLinked Successfully, ACTION_CLICK_ON_LINKEDIN_CRM_CONNECTED |
| Edit Profile | 2,669 | 854 | 2 | 0 | Open Edit Profile Page, Open Edit Profile |
| Candidate Edit Profile | 2,608 | 801 | 3 | 0 | Close Candidate Edit Profile, Save Candidate Edit Profile, Client Specific Locales |
| Scheduling Meeting Dashboard | 2,468 | 388 | 43 | 0 | Search Term, Interview Search Input By Candidate Name, Click Mark Not Completed, Click II Preview Scorecard, Copy Link, Click View Recording |
| Generative AI Notes | 2,464 | 339 | 1 | 0 | GAI - check for task with meeting |
| Job matching criteria | 2,330 | 480 | 3 | 46 | Open Preview Ideal Candidate Popup, Save job matching criteria pop-up, Open job matching criteria pop-up |
| FEATURE_SCHEDULE_SEND_EMAIL | 2,269 | 78 | 8 | 0 | ACTION_SCHEDULE_DATE_WAS_CHANGED, ACTION_SCHEDULE_SELECT_RADIO_OPTION_2, ACTION_OPEN_SCHEDULED_SEND_EMAIL_DIALOG, ACTION_SCHEDULE_SELECT_RADIO_OPTION_CUSTOM_DATETIME, ACTION_CLOSE_SCHEDULED_SEND_EMAIL_PREVIEW_DIALOG, ACTION_SCHEDULE_SELECT_RADIO_OPTION_1 |
| Xplus Source | 2,201 | 55 | 35 | 0 | query_rephrased, fetch_candidates, recommended_question, tagged_candidates_dropdown, xplus_launched, sourcing_session_end |
| Candidate ESign Details | 2,055 | 416 | 5 | 3 | Successfully Cancelled the ESign Document, Successfully Fetched ESign Documents, Successfully Resent the ESign Document, Successfully Downloaded the ESign Document, Failed to Fetch ESign Documents |
| Assign Project To Candidates | 1,977 | 375 | 2 | 0 | Bulk assigned candidates to project, Assigned project to candidate |
| Campaign summary | 1,942 | 278 | 7 | 0 | on click of save and trigger/send, Submit campaign, Send Test Email, Navigated to list page, Save List, Email Campaign Summary |
| Offer Operations | 1,925 | 266 | 1 | 0 | Open Offer Operations Popup |
| Create Position management  Job using Requisition Template | 1,921 | 49 | 4 | 0 | Load Primary Field Page Using Config and Template Details, Load Possible Values For The Field, Load Success Factor Data Using Primary Field |
| Send Offer | 1,815 | 355 | 6 | 76 | Click on Download Offer Letter, Open Send Offer Popup, Send Offer Letter to Candidate, Close Preview Offer Letter Modal, Successfully updated candidate status, Close View Offer Letter Modal |
| (blank) | 1,813 | 634 | 4 | 0 |  |
| Manage Event | 1,635 | 104 | 7 | 0 | Put Event on Hold Success, Put Event on Hold, Enable Campaign, Change candidate event status, Open Edit Event Page, Cancel Event Success |
| Jobs | 1,586 | 449 | 6 | 85 | Create New Job, Edit Job, Create New Job from Existing Job, Open create new job from existing job, Save Job as Draft, Open create new job using requisition template |
| Feature Candidates Spotlight | 1,568 | 44 | 1 | 0 | Log Candidates From Spotlights V2 |
| Filters | 1,559 | 227 | 15 | 0 |  |
| Job attachments | 1,534 | 141 | 3 | 0 | Open Attachement Preview, View Attachments, Download Attachments |
| Job Status | 1,512 | 242 | 1 | 0 | Job Status Change |
| Job Page Attachments Module | 1,508 | 88 | 2 | 0 | Cancel Job Page Attachments, View Attachments |
| Facets | 1,466 | 461 | 1 | 0 | Open Facets Panel |
| Import Candidates | 1,458 | 170 | 14 | 0 | Show information popup on bulk import for csv mapping step, Opt in to overwrite duplicate candidate, Allow sending email to registered candidates, View bulk upload instruction, Complete bulk import acition for candidates, Canceled file upload |
| Job Page Sourcing | 1,399 | 29 | 30 | 0 | jobpage_sourcing_segment_selected, jobpage_sourcing_segment_collapse_toggled, jobpage_sourcing_agent_activated, jobpage_sourcing_search_submitted, jobpage_sourcing_outreach_detail_back, jobpage_sourcing_outreach_modal_cancelled |
| Offer Template | 1,377 | 16 | 1 | 0 | Click on Offer Template |
| Placeholders Dialog | 1,314 | 296 | 5 | 0 | Remove Placeholder Tag from the Editor, Insert Placeholder to Editor, Insert Placeholder as Tag in the Editor, Close Placeholder popup, Update Placeholder Tag in the Editor |
| Filter campaigns | 1,305 | 209 | 14 | 0 |  |
| Search list | 1,302 | 87 | 1 | 0 | Search |
| Assign candidate to project | 1,297 | 294 | 1 | 0 | Open assign to project popup |
| Apply candidate to job | 1,282 | 252 | 1 | 100 | On click apply candidate to the job using RIA |
| Edit matching criteria for given entity | 1,258 | 207 | 5 | 0 | Action to add skills for matching criteria, Action to add titles for matching criteria, Action to add titles from suggested list, Action to add skills for mathcing criteria, Action to add skills from suggested list |
| Interview Templates List | 1,234 | 46 | 70 | 0 | Interview Title Input, Buffer Time Before Interview Change, Edit Calendar Group Event Slot, Add Interviewer In Custom Team, Select Interview Location, Perform Pagination |
| My Schedule | 1,209 | 137 | 19 | 0 | Reschedule Interview, Select Date, Select Next Day, II Review Meeting, Close Interview Details Popup, Decline Interview |
| Manage columns Revamp | 1,172 | 180 | 4 | 0 |  |
| Create Campaign | 1,129 | 189 | 5 | 0 | select days to prevent over emailing, Create Sms Campaign, Select list, Toggle button on/off to prevent over emailing, Create Email Campaign |
| Scheduling Links Page | 1,094 | 307 | 13 | 0 | Update Scheduling Link, Select Reccurence Update Option, Create Scheduling Link, Close Reccurence Update Option, Show Next Scheduling Link, Copy Scheduling Link |
| Feature X+ / Invite to apply for Job | 1,086 | 406 | 4 | 0 | Opted No for Personalized email, Show email popup, Opted Yes for personalized email, Opted Never show again for Personalized email |
| Assign candidate to job | 1,080 | 342 | 2 | 0 | Open assign to job popup, Assign To Job Popup |
| Add Participant | 1,080 | 121 | 4 | 0 | Open Create Candidate Popup, Add Tag, Request Create New Candidate, Add existing Candidate |
| Upload Resume | 1,037 | 63 | 2 | 0 | Candidate Created Successfully, Candidate Update Successfully |
| Invite For Intake Interview Flow | 986 | 39 | 55 | 0 | Click Save Interview And Goto Time Config Screen, Close Change Interview Timezone Popup, Click Confirm Close On Popup, Click Close Invite Success Screen Flow, Remove Employee, Select Timezone |
| Create Automation Recipe | 881 | 70 | 11 | 0 | Open filter module type select popup, Cancel create recipe, name validation, Recipe name already exists validation, Create new Automation Recipe, Automation Recipe, Cancel add/update automation recipe filter |
| Add existing candidate to job | 840 | 198 | 1 | 100 | Added existing candidates to job |
| Skills | 818 | 7 | 2 | 0 | Delete Skills, Add Skills |
| Invite to Candidate Assessment | 778 | 121 | 1 | 100 |  |
| Project AI Sourcing | 776 | 32 | 16 | 0 | Filters Applied Clicked, Toggle Filter Accordian, Filter Value Selected or Typed, Clicked on create spotlight, Open Preview Candidate Dialog, LinkedIn Profile Clicked |
| Add Event Slots | 751 | 13 | 21 | 0 | Create Scheduling Calendar Event, Select Online Meeting Channel, Custom Meeting Link Input, Select Employee, Edit Calendar Event Date Time, Add Full Day Event |
| Merge Candidate Profiles | 739 | 113 | 3 | 0 | Open Merge Candidate Profiles Popup, Merge Candidate Profiles Successful, Cancel Merge Candidate Profiles Popup |
| Drip campaign | 723 | 42 | 5 | 0 | Edit drip touch, Delete drip touch, Select Time From Picker, Preview Template, Create drip touch |
| View Recording | 718 | 230 | 1 | 0 | VIEW |
| Questionnaire list | 706 | 46 | 1 | 0 | Questionnaire search |
| INLINE_SEND_MOBILE_SMS | 698 | 52 | 7 | 0 | generate, Summarize, replace, fix spelling & grammar, delete, change tone |
| Messaging Everywhere | 674 | 121 | 8 | 0 | Unread Conversation Tab, On click open candidate profile, Archived Conversation Tab, On click hide inbox sidebar, On click open Messaging Everywhere, All Conversation Tab |
| Follow candidate | 639 | 163 | 2 | 0 | Unfollow candidate, Follow candidate |
| Automation Recipe | 637 | 96 | 6 | 0 | Duplicate Automation, Open Delete Confirmation Popup, Delete Automation, Open Edit Automation Recipe Page, Open Preview Automation Popup, toggle on/off automation recipe |
| Edit Event Slots | 628 | 12 | 9 | 0 | Remove Scheduling Calendar Event, Click On Event, Create Scheduling Calendar Event, Event Time Changed, Select Employee, Event Slots Popup Next Screen |
| Event Interview | 600 | 29 | 33 | 0 | Select Interview Checkbox, Preview Conversation, Clear Search Term, Select All Interview Checkbox, Click Manage Columns, Show Less |
| Assign Job to Recruiter | 573 | 221 | 2 | 0 | Assign Project to Other Recruiter, Assign Job to Other Recruiter |
| Employee Rediscover | 564 | 9 | 2 | 100 | add to job, dismiss |
| Event Schedule | 554 | 21 | 17 | 0 | Select template, Select Message Template Version, Toggle Expand Event Schedule, Go To Previous Screen, Search Candidate Questionnaires, Event Selected Scheduled Slot |
| Requisition Template | 544 | 10 | 1 | 0 | Click on Requisition Template |
| Additional Fields | 543 | 93 | 2 | 0 | Not supporting data type, Additional fields Validation failure |
| Create Job using Requisition Template | 533 | 61 | 5 | 0 | Load Job Page Using Config and Template Details, Job creation successful using Requisition Template, Additional fields Validation failure, Cancel Job creation using Requisition Template, Not Found Job Details Info |
| Create Sms Campaign | 533 | 22 | 13 | 0 | Change start date, Select template, Save Sms Campaign as Draft, Check schedule campaign, Duplicate Sms Campaign, proceed to earlier step in campaign flow |
| Tenant specific job dropdown | 498 | 75 | 1 | 0 | Adding the selected jobs |
| Remove Candidate from Project | 497 | 90 | 3 | 0 | Removed Multiple Candidates from project, Open remove candidate from project popup, Removed Candidate from project |
| Attachments in send email popup | 495 | 131 | 4 | 0 | Uploaded attachments to s3 bucket, Removed attachment from s3 bucket, View all Attachments, Open Forward Documents Popup |
| recurring-campaign | 480 | 158 | 0 | 0 |  |
| Offer Approval Tracking | 455 | 167 | 3 | 0 | Approver Replace successful, Approval Bypass successful, Successfully fetched Approval Tracking |
| Job xplus intake agent insights | 419 | 64 | 3 | 0 | Open Job xplus intake agent insights, Change page from job intake agent insights to sourcing, Change page from job intake agent insights to other page |
| Select campaign type | 406 | 160 | 2 | 0 | Email campaign selected, Drip campaign selected |
| Discover | 383 | 20 | 2 | 100 | dismiss, add to job |
| Close Job | 381 | 74 | 1 | 100 | Close Job Action |
| Boolean Search | 375 | 31 | 8 | 0 | Change selected option, Input Value Removed, Search, Add Filter, Input Value Entered/Selected, Reset filters |
| Offer Detail | 364 | 129 | 4 | 5 | View Offer Letter, View Offer Attachment, View Contract Letter, Failed to fetch Offer Details |
| Opt Out Candidate For Campaign | 359 | 28 | 2 | 0 | Opt Out Candidate For Campaign, Opt Out Candidate |
| Review Post Job using Requisition Template | 357 | 36 | 4 | 0 | Not Found Job Details Info, Load Job Page Using Config and Template Details, Job review post successful using Requisition Template, Cancel Job review post using Requisition Template |
| New User On boarding | 354 | 77 | 1 | 0 | Response submission |
| Scheduling Activity Center | 327 | 69 | 3 | 0 | View More, Copy Request Id, Close Dialog |
| Task edit panel | 310 | 59 | 3 | 0 | Open task edit panel, Task deleted succesfully, Close task edit panel |
| SMS Activation | 304 | 64 | 4 | 0 | Action Area Code changed, Close SMS Activation Popup, Action to Activate Number in Settings, Action Country changed |
| Privacy List | 301 | 34 | 9 | 0 |  |
| Cancel Offer Letter | 293 | 110 | 3 | 100 | Offer Letter Canceled Successfully, Close Cancel Offer Letter, Get Cancel Offer Letter Reasons |
| Group Interview Meeting Hours Preferences | 280 | 25 | 5 | 0 | Copy Slot Click, Remove Slot Click, Select Slot Start Time, Add Slot Click, Select Slot End Time |
| Feature Group Event | 271 | 14 | 41 | 0 | Click Confirm Close On Popup, Click Download Popup Submit Button, Select duration, Select SLA From Dropdown, Group event expand or collapse all meeting slots, Click Update Group Event |
| Feature work experience edit | 270 | 26 | 2 | 0 | Save edited work experience fields, Toggle edit work experience fields |
| Download Profile | 266 | 102 | 1 | 0 | Downloaded Profile |
| Documents Module | 265 | 83 | 1 | 0 | Open Forward Documents Popup |
| FEATURE_OMNICHANNEL_INBOX_WHATSAPP | 252 | 10 | 1 | 0 | Send Whatsapp Message |
| Scheduling Flows | 251 | 12 | 24 | 0 | Click Preview Scheduling Flow, Click Back Scheduling Flow Editor Screen, Select Interview Template, Click Edit Interview Template, Click Create Scheduling Flow, Click Close On Create Scheduling Flow Popup |

## 2. Errors and failures (use for quality signals, never as activity)

| Category | Events/day | Users/day | Types | % with JOB_ID | Example event types (TYPE) |
|---|---:|---:|---:|---:|---|
| On Load Hs Sync | 222,456 | 4,832 | 3 | 0 | On Load Sync Failure, On Load Sync Initiated, On Load Sync Success |
| LINKEDIN_SYNC_STATUS_API_CALL | 48,343 | 7,479 | 2 | 0 | LINKEDIN_SYNC_STATUS_API_SUCCESS, LINKEDIN_SYNC_STATUS_API_FAILURE |
| Api got failed | 24,694 | 4,178 | 1 | 0 | Invoked api |
| Error Notification | 10,122 | 2,007 | 384 | 0 |  |

## 3. System and session telemetry (always exclude from "active" or "action" counts)

These fire for every logged-in session (about 14,500 users a day), so any metric that counts them measures logins, not work:

`Check and get ODVA cookies`, `Tenant`, `Keycloak initialization time`, `Checking Installed Extensions`, `On system reboot`, `MFE_RUNTIME_METRIC`, `Page Load Performance`, `angular-module`, `On system route change triggered`, `AUTH_ALERT_SHOWN`, `IDEALTIME_ABOUT_REACH`, `IDEALTIME_REACHED`, `MANUAL_RELOGIN_LOGOUT`, `Logout`, `MANUAL_CONTINUE`, `User requested for refresh token`, `MAXTIME_REACHED`, `MANUAL_SINGOUT`, `MAXTIME_ABOUT_REACH`, `MFE_FEATURE`, `Request Body`, `Converting field value from string to number`

Also treat these as passive (views, not work) unless a metric is about viewing: `Recent Activity / On Page Load`, `Candidate / Profile Viewed` and tab changes, `Spotlights` (list views and filters), `Metrics` (home tiles), `Discovery / Action Get Job Recommendation List`, `Candidate Talent Signal`, `Global Search`, `Job Detail Panel`.

## 4. Refresh query

```sql
SELECT COALESCE(CATEGORY,'(null)') AS category, TYPE, COUNT(*) AS events,
       COUNT(DISTINCT LOWER(EMAIL)) AS users,
       ROUND(100 * COUNT_IF(JOB_ID <> '') / COUNT(*)) AS pct_job
FROM CID.RAW_SCHEMA.BEACON_CLICK_STREAM_DATA
WHERE PHENOM_REFNUM = 'CRM_EVENTS'
  AND TIME_STAMP >= '<day>' AND TIME_STAMP < DATEADD(day, 1, '<day>')
  AND EMAIL NOT ILIKE '%phenom%'
GROUP BY 1, 2
ORDER BY 3 DESC;
```

Keep the window to one day: a 30-day scan times out on the default warehouse.
