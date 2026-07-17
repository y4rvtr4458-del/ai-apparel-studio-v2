from fastapi import FastAPI, Form
from fastapi.responses import HTMLResponse
from openai import OpenAI

app = FastAPI()


@app.get("/", response_class=HTMLResponse)
async def home():
    return """
    <html>
        <body style="font-family: Arial; padding: 40px;">
            <h1>AI Apparel Studio</h1>
            <form action="/generate" method="post">
                <input name="design_prompt" placeholder="Enter design theme" required><br><br>
                <input name="quantity" type="number" value="1" min="1" max="5"><br><br>
                <input name="api_key" placeholder="OpenAI API Key" required><br><br>
                <button type="submit">Generate</button>
            </form>
        </body>
    </html>
    """


@app.post("/generate", response_class=HTMLResponse)
async def generate(api_key: str = Form(...), design_prompt: str = Form(...), quantity: int = Form(...)):
    client = OpenAI(api_key=api_key)

    slogans = []

    for _ in range(quantity):
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{
                "role": "user",
                "content": f"Generate a strong 2-6 word apparel slogan about: {design_prompt}. No punctuation."
            }]
        )
        slogans.append(response.choices[0].message.content.strip())

    result_html = "<br>".join(slogans)

    return f"""
    <html>
        <body style="font-family: Arial; padding: 40px;">
            <h1>Generated Slogans</h1>
            <p>{result_html}</p>
            <br><br>
            <a href="/">Go Back</a>
        </body>
    </html>
    """