import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()
client = OpenAI()

knowledge_map = {
    "Compilation": "knowledge/compilation.md",
    "Docker": "knowledge/docker.md",
    "Unit Test": "knowledge/unit_test.md",
    "Deployment": "knowledge/deployment.md"
}

business_rules = {
    "Compilation": {
        "priority": "P2",
        "severity": "High",
        "owner_team": "Application Development"
    },
    "Docker": {
        "priority": "P2",
        "severity": "High",
        "owner_team": "DevOps"
    },
    "Unit Test": {
        "priority": "P3",
        "severity": "Medium",
        "owner_team": "QA"
    },
    "Deployment": {
        "priority": "P1",
        "severity": "Critical",
        "owner_team": "DevOps"
    },
    "Dependency": {
        "priority": "P2",
        "severity": "High",
        "owner_team": "Application Development"
    },
    "Infrastructure": {
        "priority": "P1",
        "severity": "Critical",
        "owner_team": "Platform"
    },
    "Unknown": {
        "priority": "P4",
        "severity": "Low",
        "owner_team": "Unknown"
    }
}

for filename in os.listdir("logs"):
    filepath = os.path.join("logs", filename)

    with open(filepath, "r") as f:
        log = f.read()

    print(f"\nAnalyzing: {filename}")

    classify_prompt = f"""
Classify this Jenkins log into ONE category:
Compilation, Docker, Unit Test, Deployment, Dependency, Infrastructure, Unknown.

Return only the category name.

Log:
{log}
"""

    classification = client.responses.create(
        model="gpt-5",
        input=classify_prompt
    ).output_text.strip()

    rules = business_rules.get(classification, business_rules["Unknown"])
    knowledge_file = knowledge_map.get(classification)

    knowledge = ""
    if knowledge_file:
        with open(knowledge_file, "r") as f:
            knowledge = f.read()

    analysis_prompt = f"""
You are a Senior DevOps Engineer and CI/CD incident triage assistant.

Use the Jenkins log, business rules, and knowledge article below to create the response.

Return ONLY valid JSON:

{{
  "category": "{classification}",
  "severity": "{rules['severity']}",
  "priority": "{rules['priority']}",
  "owner_team": "{rules['owner_team']}",
  "root_cause": "",
  "recommended_fix": "",
  "jira_summary": ""
}}

Business Rules:
- Severity: {rules['severity']}
- Priority: {rules['priority']}
- Owner Team: {rules['owner_team']}

Knowledge Article:
{knowledge}

Jenkins Log:
{log}
"""

    response = client.responses.create(
        model="gpt-5",
        input=analysis_prompt
    )

    result = response.output_text
    report_name = filename.replace(".log", ".json")

    with open(f"reports/{report_name}", "w") as report:
        report.write(result)

    print(f"Category: {classification}")
    print(f"Priority: {rules['priority']}")
    print(f"Severity: {rules['severity']}")
    print(f"Owner Team: {rules['owner_team']}")
    print(f"Created report: reports/{report_name}")
