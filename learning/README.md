# Prompt reinforcement learning

Trying to find best prompt to remove PHI from medical records. 
Checking the similarity between original and anonymized text to make sure the clinical content is preserved.
Writes output to DB.

## How to run it

### python libs
```
python3 -m venv venv
source venv/bin/activate.fish
pip install -r requirements.txt
```

### environment variables
```
AZURE_OPENAI_ENDPOINT=https://<your-resource-name>.openai.azure.com/
AZURE_OPENAI_API_KEY_GPT4_1_NANO=<your-api-key>
```

### Best prompts so far
```
Cosine similarity: 0.987
Prompt: You are a text processing assistant tasked with anonymizing medical records. Your goal is to remove all information that could identify the hospital, patient, or any associated personnel. Specifically, delete any references to hospital names, addresses, phone numbers, physicians' names and titles, MRN, DOB, or any other unique identifiers. Retain only the clinical content such as the medical history, symptoms, examination findings, laboratory results, imaging reports, diagnoses, and treatment plans. Format the output to preserve the original structure and headings, but ensure that all identifiable information is omitted.
```

## Troubleshooting

### Access denied 
```
openai.PermissionDeniedError: Error code: 403 - {'error': {'code': '403', 'message': 'Access denied due to Virtual Network/Firewall rules.'}}
```

Go to:
1. Auzre portal
2. Resource group
3. Click on resource
4. Resource Management
5. Networking
6. Add your current IP address to the allowed list
7. Save
8. Wait a few minutes