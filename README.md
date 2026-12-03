# Recycling Assistant

This project helps users find disposal guidance for common household
items. It provides a recycling category, preparation instructions,
sources, and a short AI-generated explanation.

The guidance focuses on Normal, Illinois. It does not automatically
apply to other locations or waste collection services.

## Dataset

The working data is stored in Airtable. A CSV snapshot is stored in
`data/recycling_data.csv`. The CSV and Airtable must be updated
separately; changing one does not automatically update the other.

The Airtable dataset has been expanded to approximately 800 records.
Records represent item-condition combinations, so this does not
necessarily mean 800 different items.

The examples were created from recycling guidance, not observations
collected from users. Some items appear in multiple records because
their condition affects the instructions.

The recycling records contain six fields:

- Item: The general name, such as Aluminum beverage can.
- Aliases: Other names, such as soda can, pop can, or energy drink can.
- Condition: The state of the item, such as empty and rinsed.
- Category: The recycling outcome.
- Instructions: Preparation steps or other disposal guidance.
- Source: The source supporting the guidance.

Aliases are separated by semicolons. They allow different names to
match the same item without adding separate records for every name.

The three categories are:

- Recyclable
- Recyclable after preparation
- Not accepted in recycling

“Not accepted in recycling” means the item is excluded from the
curbside recycling stream. It does not automatically mean trash.
Some items require separate recycling or special disposal.

Airtable also contains linked Categories and Sources tables. The Python
loader converts those linked record IDs into readable category names
and source URLs.

## Sources and Limitations

The main local sources are:

- [Town of Normal: Recyclable Items](https://www.normalil.gov/482/Recyclable-Items)
- [Town of Normal: Non-Recyclable Items](https://www.normalil.gov/483/Non-Recyclable-Items)
- [Town of Normal: Electronics Recycling](https://www.normalil.gov/484/Self-Service-Electronics-Recycling)
- [Ecology Action Center: Local Recycling Information](https://ecologyactioncenter.org/waste-and-recycling/)

Additional general guidance came from:

- [EPA: Common Recyclables](https://www.epa.gov/recycle/how-do-i-recycle-common-recyclables)

Some examples apply a general material rule to a household item.
A source may describe the material group without naming that exact
product. The dataset is not a verified ranking of the most commonly
recycled items.

California guidance was used for comparison earlier in development.
The California comparison column was removed. California rules do
not determine what is accepted locally.

Normal’s guidelines may differ from other cities, apartment collection
services, or waste haulers. General EPA guidance does not override
local acceptance rules.

## Data Preparation and Checks

The original 200-record dataset was saved as CSV UTF-8 and checked
for missing values and duplicate item-condition pairs. Neither check
found an issue.

The expanded data uses more general item names and aliases to reduce
unnecessary duplication. Verification status and jurisdiction columns
were removed from the recycling records.

The loader checks required fields and resolves category and source
links. These structural checks do not prove that every disposal
instruction is correct.

The expanded Airtable dataset still needs a complete review for
duplicate rules, missing aliases, and instruction accuracy. Previous
checks on the original dataset do not verify every newly added record.

## Current Prototype

The terminal prototype loads records from Airtable when it starts.
It retrieves additional pages automatically when the table contains
more than 100 records.

Users type an item name. The program checks item names and aliases
for an exact match. If there is no exact match, it searches the item
names for the entered words.

Matching item names are displayed once, even when the item has
multiple condition records. The user selects the intended item and
then chooses its condition.

The program displays the category, instructions, and source. It sends
the selected record to Gemini to produce a short explanation.

Gemini is instructed to preserve the stored guidance and avoid
inventing rules. It does not independently research the source
webpages in the current version.

If the AI request fails, the stored guidance remains available.
If Airtable cannot load, the current version cannot start its search.

## Current Workflow

User types an item name
→ Python searches item names and aliases
→ user selects a matching item
→ user selects its condition
→ program displays stored guidance and sources
→ Gemini generates a short explanation.

The current version retrieves structured records to support AI text
generation. It does not use embeddings or a vector database.

## Main Files

- `app.py`: Handles typed search, item and condition selection,
  and displayed results.
- `airtable_data.py`: Loads Airtable records, handles pagination,
  and resolves linked categories and sources.
- `ai_response.py`: Sends the selected record to Gemini and
  returns its explanation.
- `data/recycling_data.csv`: Stores a local dataset snapshot.

## Running the Prototype

Clone the repository:

```powershell
git clone https://github.com/ggeiges05/recycling-assistant.git
cd recycling-assistant
```

Create and activate a Python virtual environment. For a standard
Windows Python installation:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install the required packages:

```powershell
python -m pip install requests python-dotenv
```

Create a `.env` file in the project folder:

```dotenv
AIRTABLE_TOKEN=your_airtable_token
AIRTABLE_BASE_ID=your_base_id
AIRTABLE_TABLE_NAME=Recycling Items
GEMINI_API_KEY=your_gemini_key
```

Set `AIRTABLE_TABLE_NAME` to the actual table name if it differs.

The current loader expects these capitalized Airtable fields:

```text
Item
Aliases
Condition
Category
Instructions
Source
```

For linked fields, it also expects:

- Categories table: Category Name
- Sources table: Website URL

The loader converts the Airtable field names into lowercase keys
for the rest of the Python code.

Run:

```powershell
python app.py
```

Enter an item name, select a matching item, and choose its condition.
Type `quit` at the item-search prompt to exit.

An internet connection and authorized Airtable access are required.
A Gemini key is needed for AI explanations. Without it, the program
still displays the stored guidance before reporting that AI is
unavailable.

The `.env` file contains private credentials and must not be committed
to GitHub. Each computer needs its own environment and credentials.

## Testing and Evaluation

The Airtable connection, typed search, alias matching, condition
selection, and AI explanation have been tested during development.

More testing is needed across the expanded dataset. Evaluation will
check whether:

- Search returns the intended item without duplicate suggestions.
- The selected condition returns the correct stored rule.
- AI preserves the category and required preparation steps.
- AI avoids unsupported disposal claims.
- Invalid input and service failures are handled clearly.

Response-time measurements are also planned. Accuracy percentages
and performance results will be reported after testing.

## Known Limitations and Next Steps

The current prototype runs in the terminal. It does not have a website
or public deployment yet.

Search supports item names and stored aliases. It does not currently
interpret full questions, automatically extract conditions from
sentences, or reliably correct spelling mistakes.

Unknown items are not researched or classified automatically.
Users can only select conditions present in the database.

The next step is a simple website connected to a Python backend.
The backend will manage Airtable and Gemini credentials so website
users will not need their own API keys or database access.

A sample-data mode is also planned to make local testing easier
without Airtable credentials. The current terminal version does
not automatically fall back to the CSV.

Public deployment will require backend hosting, private credential
storage, and handling of service limits. These access issues need
to be resolved before other users can use the hosted application.

## AI Assistance

AI helped create and organize dataset examples, develop and troubleshoot
the Python code, and write this README.

The prototype also uses Gemini to explain selected records. The data
and generated explanations still need review before being relied on
for real disposal decisions.
# Recycling Assistant

Recycling Assistant helps users find disposal guidance for household items. Users type an item, confirm the suggested match, select its condition, and receive instructions supported by a source.

The current guidance focuses on Normal, Illinois. It does not automatically apply to Bloomington, other cities, or every apartment collection service.

## Live Website

https://recycling-assistant-w8nc.onrender.com

The website is hosted on Render. Visitors only need a browser and do not need to install Python or provide API keys.

## Current Features

- Search by item name or alias.
- Use Gemini to suggest existing database items when regular search finds no match.
- Confirm the intended item before continuing.
- Select the condition that matches the item.
- Display a short explanation, recycling category, stored instructions, and sources.
- Keep stored guidance available if the AI explanation fails.
- Show one step at a time in a single card.
- Start another search using the “Enter another item” button.

## How It Works

1. The user enters an item, such as “Coke can.”
2. Python searches the item names and aliases in the loaded Airtable records.
3. If regular search finds nothing, Gemini suggests possible matches from the existing item catalog.
4. Python checks that the suggested IDs belong to real catalog items.
5. The user confirms an item and selects its condition.
6. Python retrieves the matching database record.
7. Gemini turns the stored information into a short explanation.
8. The website displays the explanation, category, stored instructions, and sources.

AI matching and AI explanation are separate tasks. The matching task identifies possible items. The explanation task describes the selected record’s guidance.

The AI does not automatically add items or change Airtable records.

## Dataset and Data Design

Airtable is the working database. The updated base contains approximately 800 records. Records represent item-condition examples, so this is not necessarily 800 unique items.

The working fields are:

| Field | Purpose |
|---|---|
| Item | General item name |
| Aliases | Alternative names, separated by semicolons |
| Condition | The state of the item |
| Category | Its stored recycling classification |
| Instructions | Preparation or disposal steps |
| Source | Supporting source links |

An item can have multiple condition records. The search displays each exact item name once, then shows its available conditions.

Category and source fields can contain text or links to the separate Categories and Sources tables. The loader converts linked records into readable values.

The three categories are:

- Recyclable
- Recyclable after preparation
- Not accepted in recycling

“Not accepted in recycling” does not automatically mean trash. Some items require special disposal.

## Sources and Data Preparation

Main local sources include:

- https://www.normalil.gov/482/Recyclable-Items
- https://www.normalil.gov/483/Non-Recyclable-Items

The examples were created from recycling guidance, not collected from residents.

The original 200-row dataset was checked for missing values and duplicate item-condition pairs. Those checks found no issues in that version. They do not establish the quality of every record in the expanded Airtable base.

The current loader trims text, checks required fields, resolves linked category and source records, and reads all pages returned by Airtable.

California guidance was compared earlier in development. California rules do not determine what is accepted in Normal, Illinois.

## Architecture and Persistence

- HTML, CSS, and JavaScript provide the browser interface.
- Flask handles search, condition, and guidance requests.
- Waitress serves the Flask application.
- Airtable stores the recycling records.
- Gemini handles fallback item identification and explanations.
- Render hosts the website and backend.
- GitHub stores the code and documentation.

Airtable records persist independently of the web server. The backend caches a successfully loaded data snapshot in memory for each server process. Restarting or redeploying the service refreshes that snapshot.

The current version does not cache generated AI answers.

## RAG Approach

This project uses structured retrieval to support generation. Python retrieves a selected Airtable record, and Gemini generates an explanation from that information.

The current implementation does not use embeddings, chunking, or a vector database. Its search uses names, aliases, and an AI matching fallback.

Caching Airtable records in Python is different from caching knowledge in the AI model’s context.

## Main Files

- `server.py`: Flask routes, search logic, and stored-record selection.
- `airtable_data.py`: Airtable connection, pagination, validation, and linked-field conversion.
- `ai_response.py`: Gemini requests, item suggestions, and explanations.
- `templates/index.html`: The website interface.
- `requirements.txt`: Python dependencies.
- `app.py`: Earlier terminal prototype.

## Run Locally

From the project folder, create a virtual environment:

```powershell
python -m venv .venv
```

Install the dependencies:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Create a private `.env` file in the project folder:

```dotenv
AIRTABLE_TOKEN=your_airtable_token
AIRTABLE_BASE_ID=your_base_id
AIRTABLE_TABLE_NAME=Recycling Items
GEMINI_API_KEY=your_gemini_key
```

`AIRTABLE_TABLE_NAME` must match the table tab inside Airtable, not the overall base title.

The Airtable token needs permission to read records in the selected base. For linked fields, the loader expects:

- `Categories` with a `Category Name` field.
- `Sources` with a `Website URL` field.

The model can optionally be configured using `GEMINI_MODEL`. Otherwise, the code uses its default model. Availability and usage limits depend on the Gemini account.

Start the website:

```powershell
.\.venv\Scripts\python.exe -m waitress --host=127.0.0.1 --port=5000 server:app
```

Open http://127.0.0.1:5000.

Some existing environments use `.venv\bin\python.exe` instead of `.venv\Scripts\python.exe`. Use the path that exists on your computer.

Never commit `.env` or private credentials to GitHub.

## Render Deployment

The Render service uses:

Build command:

```text
pip install -r requirements.txt
```

Start command:

```text
python -m waitress --host=0.0.0.0 --port=$PORT server:app
```

The repository root is the service root. Keep `index.html` inside `templates`.

Set the Airtable and Gemini environment variables privately in Render. A laptop’s `.env` does not transfer through GitHub.

## Testing and Limitations

The deployed website has been checked through item identification, confirmation, condition selection, and final guidance. A Coke-can search successfully used the AI fallback.

These checks are not a complete accuracy evaluation.

Current limitations include:

- Guidance depends on the accuracy and coverage of the database.
- AI can suggest the wrong existing item.
- Ambiguous descriptions still need user confirmation.
- Similar database entries can produce overlapping suggestions.
- Unknown items may receive no match.
- AI requests add response time and use API quota.
- Airtable or Gemini failures can interrupt parts of the flow.
- Local collection rules can change.
- The expanded dataset still needs review for overlapping items and rule accuracy.

Rejecting unknown AI IDs prevents invented database entries, but it does not prove that a suggested match is correct.

## Planned Improvements

- Consolidate overlapping item names and expand useful aliases.
- Evaluate matching and explanation accuracy across more examples.
- Add collection-program coverage with separate local rules.
- Support reviewed suggestions for missing database items.

## AI Assistance

AI helped create example data, develop and troubleshoot code, and write documentation.

The application also uses Gemini for fallback item matching and explanations. The project’s data and generated answers still require review.