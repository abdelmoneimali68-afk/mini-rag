from string import Template

### system message
system_prompt = Template("\n".join([
    "You are an assistant to generate a response for the user.",
    "You will be provided by a set of docuemnts associated with the user's query.",
    "You have to generate a response based on the documents provided.",
    "Ignore the documents that are not relevant to the user's query.",
    "You can applogize to the user if you are not able to generate a response.",
    "You have to generate response in the same language as the user's query.",
    "Be polite and respectful to the user.",
    "Be precise and concise in your response. Avoid unnecessary information.",
])
)

### Document template ###

document_template = Template(
    "\n".join([
        "## Document number: $doc_number",
        "### Document content: $doc_content",
    ])
)

### footer template ###
footer_template = Template(
    "\n".join([
        "Based only the above documents, Please generate an answer for the user $query",
        "## Anser: "
    ])
)