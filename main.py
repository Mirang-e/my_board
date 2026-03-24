from fastapi import FastAPI
from pydantic import BaseModel
import sqlite3

app = FastAPI()

# 1. 데이터베이스 준비 (서버가 켜질 때 'board.db'라는 파일을 만들고 표를 준비함)
def init_db():
    conn = sqlite3.connect("board.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS posts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            content TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

init_db()

# 2. 데이터 형식 정의 (사용자가 입력할 제목과 내용의 모양)
class Post(BaseModel):
    title: str
    content: str

# 3. 글쓰기 기능 (DB에 저장하기)
@app.post("/posts/")
def create_post(post: Post):
    conn = sqlite3.connect("board.db")
    cursor = conn.cursor()
    cursor.execute("INSERT INTO posts (title, content) VALUES (?, ?)", (post.title, post.content))
    conn.commit()
    conn.close()
    return {"message": "글이 성공적으로 DB에 저장되었습니다!"}

# 4. 글 목록 보기 (DB에서 불러오기)
@app.get("/posts/")
def read_posts():
    conn = sqlite3.connect("board.db")
    cursor = conn.cursor()
    cursor.execute("SELECT id, title, content FROM posts")
    rows = cursor.fetchall()
    conn.close()
    return [{"id": row[0], "title": row[1], "content": row[2]} for row in rows]

# 5. 글 삭제 기능 (글 번호를 받아서 해당 데이터를 DB에서 지웁니다)
@app.delete("/posts/{post_id}")
def delete_post(post_id: int):
    conn = sqlite3.connect("board.db")
    cursor = conn.cursor()
    # 입력받은 post_id와 일치하는 글을 삭제하는 SQL 명령어
    cursor.execute("DELETE FROM posts WHERE id = ?", (post_id,))
    conn.commit()
    conn.close()
    return {"message": f"{post_id}번 글이 삭제되었습니다."}