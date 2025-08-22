from database import session
from models import AIInterpretation, PageContent

def add_gpt_response(page_id: int, gpt_text: str):
    interp = AIInterpretation(page_id=page_id, gpt_response=gpt_text)
    session.add(interp)
    session.commit()
    print(f"[💡] Added GPT response for page_id={page_id}")

# Example: manually inject GPT output
if __name__ == "__main__":
    page = session.query(PageContent).filter_by(title="Example Song").first()
    if page:
        gpt_text = "This is the AI interpretation of the lyrics..."
        add_gpt_response(page.id, gpt_text)
    else:
        print("Page not found.")