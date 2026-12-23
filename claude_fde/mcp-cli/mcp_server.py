from pydantic import Field
from mcp.server.fastmcp import FastMCP
from mcp.server.fastmcp.prompts import base

mcp = FastMCP("DocumentMCP", log_level="ERROR")


docs = {
    "deposition.md": "This deposition covers the testimony of Angela Smith, P.E.",
    "report.pdf": "The report details the state of a 20m condenser tower.",
    "financials.docx": "These financials outline the project's budget and expenditures.",
    "outlook.pdf": "This document presents the projected future performance of the system.",
    "plan.md": "The plan outlines the steps for the project's implementation.",
    "spec.txt": "These specifications define the technical requirements for the equipment.",
}

# TODO: Write a tool to read a doc
@mcp.tool(
    name="read_doc_contents",
    description="Retrieve the contents of a document by its ID."
)
def read_document(
    doc_id: str = Field(description="Document ID to retrieve")
) -> str:
    # TODO: Validate the document exists
    if doc_id not in docs:
        raise ValueError(f"Doc with id {doc_id} not found")

    # TODO: Return the document contents
    return docs[doc_id]


# TODO: Write a tool to edit a doc
@mcp.tool(
    name="edit_document",
    description="Edit document by replacing a string with new string contents"
)
def edit_document(
    doc_id: str = Field(description="Document id ot retrieve"),
    old_str: str = Field(description="text to replace. exact match"),
    new_str: str = Field(description="contents of new string"),
):
    if doc_id not in docs:
        raise ValueError(f"Doc with id {doc_id} not found")

    if not old_str or old_str not in docs[doc_id]:
        raise ValueError("Target text is empty or not found")

    docs[doc_id] = docs[doc_id].replace(old_str, new_str)




# TODO: Write a resource to return all doc id's
@mcp.resource("docs://documents", mime_type="application/json")
def list_docs() -> list[str]:
    return list(docs.keys())


# TODO: Write a resource to return the contents of a particular doc
@mcp.resource("docs://documents/{doc_id}", mime_type="text/plain")
def fetch_doc(doc_id: str) -> str:
    if doc_id not in docs:
        raise ValueError(f"Doc with id {doc_id} not found")
    return docs[doc_id]


# TODO: Write a prompt to rewrite a doc in markdown format
@mcp.prompt(
    name="format",
    description="Rewrites the contents of the document in Markdown format.",
)
def format_document(
    doc_id: str = Field(description="Id of the document to format"),
) -> list[base.Message]:
    prompt = f"""
    First, use the read_doc_contents tool to retrieve the document.
    Your goal is to reformat a document to be written with markdown syntax.

    The id of the document you need to reformat is:
    <document_id>
    {doc_id}
    </document_id>

    Add in headers, bullet points, tables, etc as necessary. Feel free to add in extra text, but don't change the meaning of the report.
    Use the 'edit_document' tool to edit the document. After the document has been edited, respond with the final version of the doc. Don't explain your changes.
    """

    return [base.UserMessage(prompt)]

# TODO: Write a prompt to summarize a doc
@mcp.prompt(
    name="summarize",
    description="Summarize the contents of the document.",
)
def summarize_document(
    doc_id: str = Field(description="Id of the document to summarize"),
) -> list[base.Message]:
    prompt = f"""
    First, use the read_doc_contents tool to retrieve the document.
    Your goal is to summarize a document.

    The id of the document you need to summarize is:
    <document_id>
    {doc_id}
    </document_id>

    Be succinct and do not add or make up any new information.
    """

    return [base.UserMessage(prompt)]

if __name__ == "__main__":
    mcp.run(transport="stdio")
