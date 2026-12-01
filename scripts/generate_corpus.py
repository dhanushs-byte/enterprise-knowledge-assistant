from pathlib import Path
from docx import Document

BASE = Path(__file__).resolve().parents[1]
OUT = BASE / "data" / "raw"
OUT.mkdir(parents=True, exist_ok=True)

docs = [
("HR", "Leave Policy", "Employees receive 12 casual leaves per calendar year. Casual leave requests should be submitted to the reporting manager. Unused casual leave is not carried forward."),
("HR", "Work From Home Policy", "Eligible employees may request up to two work-from-home days per week with manager approval. Teams may require office attendance for customer meetings."),
("HR", "Code of Conduct", "Employees must act respectfully, protect confidential information, disclose conflicts of interest and report suspected misconduct through the ethics channel."),
("HR", "Onboarding Policy", "New employees complete identity verification, payroll setup, security training and role-specific orientation during their first week."),
("HR", "Performance Review", "Performance reviews are conducted twice a year. Managers assess goals, collaboration, quality of work and development needs."),
("HR", "Travel Reimbursement", "Business travel requires prior approval. Employees must submit itemized receipts within 15 calendar days after completing the trip."),
("HR", "Parental Leave", "Employees should contact Human Resources to confirm eligibility, required documents and applicable statutory leave provisions."),
("HR", "Attendance Policy", "Employees are expected to follow their assigned work schedule and notify their manager promptly about unexpected absence."),
("HR", "Learning Budget", "Eligible employees may request reimbursement for approved role-related courses after manager approval and proof of completion."),
("HR", "Grievance Process", "Employees may raise workplace concerns with their manager or Human Resources. Reports are handled confidentially where possible."),
("IT", "Password Policy", "Passwords must be unique, at least 12 characters long and must not be shared. Multi-factor authentication is required for remote access."),
("IT", "Device Security", "Company laptops must use disk encryption, automatic screen lock and approved endpoint protection. Lost devices must be reported immediately."),
("IT", "Email Security", "Employees must not open unexpected attachments or disclose credentials by email. Suspicious messages should be reported to IT."),
("IT", "VPN Access", "Remote access to internal systems requires the company VPN and multi-factor authentication. Access is limited to approved users."),
("IT", "Software Installation", "Only approved software may be installed on company-managed devices. Employees should submit software requests to IT support."),
("IT", "Data Classification", "Company information is classified as Public, Internal, Confidential or Restricted. Handling must follow the assigned classification."),
("IT", "Backup Policy", "Critical business data is backed up according to system recovery requirements. Users should store work in approved managed locations."),
("IT", "Incident Response", "Security incidents must be reported to the IT service desk immediately. Do not delete evidence or investigate independently."),
("IT", "Access Management", "System access is granted on a least-privilege basis and reviewed periodically. Managers must request removal when roles change."),
("IT", "Acceptable Use", "Company systems are provided for business use. Users must not bypass security controls or use systems for unlawful activities."),
("Finance", "Expense Policy", "Business expenses require a valid business purpose, manager approval and itemized receipts. Personal expenses are not reimbursable."),
("Finance", "Purchase Approval", "Purchase requests must include business justification, estimated cost, vendor details and budget owner approval."),
("Finance", "Invoice Processing", "Invoices should include purchase order details, supplier information, invoice date and payment terms before submission."),
("Finance", "Payment Terms", "Standard supplier payment terms are defined in the executed contract. Exceptions require Finance approval."),
("Finance", "Petty Cash", "Petty cash is limited to approved minor business expenses. Every withdrawal must be supported by a receipt and reconciliation."),
("Finance", "Budget Review", "Department budget owners review actual spending against approved budgets monthly and explain material variances."),
("Finance", "Asset Register", "Finance maintains a register of capital assets including acquisition date, cost, owner, location and disposal details."),
("Finance", "Vendor Due Diligence", "New vendors must complete identity, compliance and banking verification before payment setup."),
("Finance", "Tax Documentation", "Employees and suppliers must provide applicable tax documentation to Finance within communicated deadlines."),
("Finance", "Financial Reporting", "Monthly management reports summarize revenue, operating costs, cash position and notable budget variances."),
("Operations", "Business Continuity", "Critical teams maintain continuity procedures, named backups and recovery priorities for essential business services."),
("Operations", "Customer Complaint", "Customer complaints should be logged, acknowledged promptly, assigned an owner and tracked until resolution."),
("Operations", "Quality Assurance", "Deliverables are checked against documented acceptance criteria before release to customers."),
("Operations", "Change Management", "Material operational changes require impact assessment, owner approval, communication and a rollback plan."),
("Operations", "Supplier Management", "Supplier performance is reviewed against service quality, delivery, responsiveness and contractual commitments."),
("Operations", "Meeting Guidelines", "Meetings should have a clear purpose, agenda, required attendees and recorded actions with owners and due dates."),
("Operations", "Document Retention", "Business records must be retained according to the approved retention schedule and legal requirements."),
("Operations", "Emergency Contacts", "Teams must keep emergency contact details current and follow the site-specific emergency communication plan."),
("Operations", "Service Level", "Service owners define response and resolution targets according to business impact and customer commitments."),
("Operations", "Release Checklist", "Before release, teams verify tests, approvals, monitoring, support readiness and rollback procedures."),
("Legal", "Confidentiality", "Confidential company information may only be shared with authorized recipients for legitimate business purposes."),
("Legal", "Contract Review", "Contracts must be reviewed by the authorized legal or procurement representative before signature."),
("Legal", "Privacy Principles", "Personal data must be collected for a defined purpose, accessed only when necessary and protected against unauthorized disclosure."),
("Legal", "Records Hold", "When a legal hold is issued, relevant records must be preserved and normal deletion must be suspended."),
("Legal", "Intellectual Property", "Employees must follow company policies for ownership, licensing and protection of intellectual property."),
("Legal", "Conflict of Interest", "Potential conflicts of interest must be disclosed promptly to the manager or compliance representative."),
("Legal", "Anti-Bribery", "Employees must not offer, request or accept improper payments or benefits to influence business decisions."),
("Legal", "External Communications", "Only authorized spokespersons may make official public statements on behalf of the company."),
("Legal", "Whistleblower Policy", "Employees may report suspected fraud, safety violations or misconduct through approved reporting channels."),
("Legal", "Policy Exceptions", "Exceptions to company policy require documented business justification and approval from the designated policy owner."),
("Customer Support", "Ticket Priority", "Critical incidents affecting many customers or essential services receive the highest response priority."),
("Customer Support", "Escalation Policy", "Unresolved customer issues should be escalated to the next support tier with investigation notes and impact details."),
]
for i, (dept, title, body) in enumerate(docs, start=1):
    doc = Document()
    doc.add_heading(title, 0)
    doc.add_paragraph(f"Department: {dept}")
    doc.add_paragraph(f"Document ID: CORP-{i:03d}")
    doc.add_heading("Policy / Guidance", level=1)
    doc.add_paragraph(body)
    doc.add_paragraph("Document owner: " + dept + " Department")
    doc.save(OUT / f"{i:03d}_{dept.lower().replace(' ', '_')}_{title.lower().replace(' ', '_')}.docx")

(BASE / "sources.md").write_text(
    "# Sources\\n\\nThis starter corpus contains 52 generated internal-policy examples created for training and demonstration. "
    "They are synthetic and are not legal, HR, security or financial advice. Replace or supplement them with approved company documents before production use.\\n",
    encoding="utf-8"
)
print(f"Generated {len(docs)} DOCX documents in {OUT}")
