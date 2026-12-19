# One-Day Build Guide: watsonx Assistant + Flask API

IBM's UI changes often, so button names may differ slightly. The logic stays the same.

## Hour 0-1: Deploy the API
1. Push this project to GitHub.
2. On render.com: New > Blueprint (uses render.yaml) or Web Service with
   build `pip install -r requirements.txt`, start `gunicorn app:app`.
3. Copy the generated HELPDESK_API_KEY from Environment settings.
4. Test: `curl https://YOUR-APP.onrender.com/health` (free tier takes ~50s to wake up).

## Hour 1-2: Create the assistant
1. Sign up at cloud.ibm.com, then create a watsonx Assistant (Lite/free plan).
2. Create a new assistant, name it "HR IT Helpdesk".

## Hour 2-3: Add the custom extension
1. Edit openapi.yaml: set `servers.url` to your Render URL.
2. In the assistant: Integrations > Build custom extension > upload openapi.yaml.
3. Authentication: API key, header name `X-API-Key`, paste your key.
4. Add the extension to the assistant and test one operation.

## Hour 3-6: Build the actions
Create these actions (Actions > Create action). Use the "Call an extension" step.

### 1. Check leave balance
- Trigger examples: "how many leaves do I have", "check my leave balance", "leave days left"
- Step 1: ask "What is your employee ID?" (free text) -> variable employee_id
- Step 2: Call extension getLeaveBalance, employee_id = employee_id
- Step 3 (success): "Hi <name>, you have <total_days> days left: casual <casual>, sick <sick>, earned <earned>."
- Step 4 (failure/404): "I could not find that employee ID. Please check and try again."

### 2. Raise a ticket
- Trigger examples: "raise a ticket", "my laptop is not working", "I need help with payroll"
- Step 1: ask employee ID
- Step 2: ask category (options: HR, IT, Payroll, Facilities)
- Step 3: ask description (free text)
- Step 4: confirm ("Create a <category> ticket: <description>?" Yes/No)
- Step 5: Call extension createTicket; reply "Done! Your ticket ID is <ticket_id>."
- Step 6 (failure): show the API error message.

### 3. Ticket status
- Trigger examples: "status of my ticket", "where is TKT-1001"
- Step 1: ask ticket ID -> Step 2: call getTicketStatus -> reply with status and category.

### 4. Password reset
- Trigger examples: "forgot my password", "reset password", "account locked"
- Step 1: ask employee ID -> Step 2: call resetPassword -> reply with the message.

### 5. Fallback
- Edit the built-in fallback: "I can help with leave balance, tickets, ticket status
  and password resets. Would you like to raise a ticket?"

## Hour 6-7: RAG (stretch goal)
Goal: answer "How many casual leaves do I get?" from docs/policies.
1. In the assistant, open Conversational search (or "Search" integration).
2. Connect a Watson Discovery project and upload docs/policies/*.md,
   or use the built-in options your plan offers.
3. Test questions: "Do I need a medical certificate for sick leave?",
   "How often do passwords expire?"
If the free plan blocks this, skip it and mention it as future work in the README.

## Hour 7-8: Test and polish
Test cases: invalid employee ID (X999), invalid ticket ID, empty description,
changing your mind mid-flow, nonsense input.
Take 4-5 screenshots and record a 2-minute screen demo.
