from fastapi import FastAPI, Form
from fastapi.responses import HTMLResponse
from openai import OpenAI

app = FastAPI()


@app.get("/", response_class=HTMLResponse)
async def home():
    return """
    <html>
        <head>
            <title>AI Apparel Studio</title>
            <style>
                body { font-family: -apple-system, BlinkMacSystemFont, sans-serif; background: #f5f5f7; padding: 40px; }
                .card { background: white; padding: 40px; border-radius: 16px; max-width: 600px; margin: auto; box-shadow: 0 10px 30px rgba(0,0,0,0.08); }
                input, button { width: 100%; padding: 12px; margin-top: 10px; border-radius: 8px; border: 1px solid #ddd; box-sizing: border-box; }
                button { background: black; color: white; border: none; cursor: pointer; }
                button:hover { opacity: 0.9; }
            </style>
        </head>
        <body>
            <div class="card">
                <h1>AI Apparel Studio</h1>
                <form action="/generate" method="post">
                    <input name="design_prompt" placeholder="Enter design theme" required>
                    <input name="quantity" type="number" value="1" min="1" max="5">
                    <input name="api_key" placeholder="OpenAI API Key" required>
                    <button type="submit">Generate</button>
                </form>
            </div>
        </body>
    </html>
    """


@app.post("/generate", response_class=HTMLResponse)
async def generate(
    api_key: str = Form(...),
    design_prompt: str = Form(...),
    quantity: int = Form(...),
):
    client = OpenAI(api_key=api_key)
    designs = []

    for _ in range(quantity):
        slogan_response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{
                "role": "user",
                "content": (
                    f"Generate a strong 2-6 word apparel slogan about: {design_prompt}. "
                    "No punctuation."
                ),
            }],
        )
        slogan = slogan_response.choices[0].message.content.strip()

        image_response = client.images.generate(
            model="dall-e-3",
            prompt=(
                f"Minimalist t-shirt design graphic featuring the text '{slogan}'. "
                f"Theme: {design_prompt}. Clean vector style, white background, "
                "print-ready apparel design."
            ),
            size="1024x1024",
            response_format="b64_json",
            n=1,
        )

        b64_image = image_response.data[0].b64_json
        designs.append(
            f"""
            <div style="margin-bottom: 32px;">
                <h3>{slogan}</h3>
                <img src="data:image/png;base64,{b64_image}" alt="{slogan}" style="max-width: 100%; border-radius: 8px;">
            </div>
            """
        )

    designs_html = "".join(designs)

    return f"""
    <html>
        <head>
            <title>Generated Designs</title>
            <style>
                body {{ font-family: -apple-system, BlinkMacSystemFont, sans-serif; background: #f5f5f7; padding: 40px; }}
                .card {{ background: white; padding: 40px; border-radius: 16px; max-width: 700px; margin: auto; box-shadow: 0 10px 30px rgba(0,0,0,0.08); }}
                a {{ color: black; }}
            </style>
        </head>
        <body>
            <div class="card">
                <h1>Generated Designs</h1>
                {designs_html}
                <br>
                <a href="/">Go Back</a>
            </div>
        </body>
    </html>
    """
