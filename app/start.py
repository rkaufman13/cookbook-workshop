from config import get_settings
from fastapi import FastAPI, Request, status
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from github_api_helpers import create_pr_off_main
from pydantic import BaseModel, Field
from recipe_parsing import parse_recipe
from templatizer import generate_and_encode_template
from validators import contains_url

settings = get_settings()
pattern = f"{settings.admin_email}"
github_api_key = settings.github_api_key


class EmailPayload(BaseModel):
    Date: str
    from_email: str = Field(..., alias="from")
    stripped_text: str = Field(..., alias="stripped-text")
    recipient: str = Field(..., pattern=pattern)


class IncomingEmail(BaseModel):
    payload: EmailPayload


app = FastAPI()


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content=jsonable_encoder({"detail": exc.errors(), "body": exc.body}),
    )


@app.get("/")
async def root():
    return {"message": "Hello World"}


@app.post("/test-message")
async def test_message(message: IncomingEmail):
    message_body = message.payload.stripped_text
    recipe_urls = contains_url(message_body)
    if not len(recipe_urls):
        return {"message": "no url(s) found in message body"}
    for recipe_url in recipe_urls:
        recipe = parse_recipe(recipe_url)
        if recipe:
            return recipe
    return {"message": f"no recipe found at URL {recipe_url}"}


@app.post("/incoming-message")
async def parse_message(message: IncomingEmail):
    message_body = message.payload.stripped_text
    message_sender = message.payload.from_email.split(" ")[0].replace('"', "")
    recipe_urls = contains_url(message_body)
    if not len(recipe_urls):
        return {"message": "no url(s) found in message body"}
    for recipe_url in recipe_urls:
        recipe = parse_recipe(recipe_url)
        if recipe:
            encoded_template, filename = generate_and_encode_template(
                recipe, message_sender
            )
            create_pr_off_main(encoded_template, filename)
            return {"message": f"recipe found at URL {recipe_url}, opening PR"}
    return {"message": f"no recipe found at URL {recipe_url}"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8013)
