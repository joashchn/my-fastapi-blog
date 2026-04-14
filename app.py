from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)
templates = Jinja2Templates(directory="templates")

# 内存存储
posts: list[dict] = []
next_id: int = 1


class PostCreate(BaseModel):
    title: str
    content: str


# ========== 页面路由 ==========

@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse(request, "index.html", context={"posts": posts})


@app.get("/new", response_class=HTMLResponse)
async def new_post_page(request: Request):
    return templates.TemplateResponse(request, "new.html")


@app.post("/new", response_class=HTMLResponse)
async def create_post_form(title: str = Form(...), content: str = Form(...)):
    global next_id
    posts.append({"id": next_id, "title": title, "content": content})
    next_id += 1
    return RedirectResponse(url="/", status_code=303)


@app.get("/post/{post_id}", response_class=HTMLResponse)
async def post_detail(request: Request, post_id: int):
    post = next((p for p in posts if p["id"] == post_id), None)
    if not post:
        return HTMLResponse("<h1>文章不存在</h1>", status_code=404)
    return templates.TemplateResponse(request, "detail.html", context={"post": post})


# ========== REST API ==========

@app.get("/api/posts")
async def api_list_posts():
    return posts


@app.post("/api/posts", status_code=201)
async def api_create_post(body: PostCreate):
    global next_id
    post = {"id": next_id, "title": body.title, "content": body.content}
    posts.append(post)
    next_id += 1
    return post


@app.delete("/api/posts/{post_id}")
async def api_delete_post(post_id: int):
    global posts
    before = len(posts)
    posts = [p for p in posts if p["id"] != post_id]
    if len(posts) == before:
        return {"detail": "not found"}
    return {"detail": "deleted"}
