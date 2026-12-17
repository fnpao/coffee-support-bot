import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession

from app.main import app
from app.database import Base, get_db

TEST_DB_URL = "sqlite+aiosqlite:///./test_coffee.db"
test_engine = create_async_engine(TEST_DB_URL, echo=False)
TestSessionLocal = async_sessionmaker(
    test_engine, class_=AsyncSession, expire_on_commit=False
)


async def override_get_db():
    async with TestSessionLocal() as session:
        yield session


app.dependency_overrides[get_db] = override_get_db


@pytest_asyncio.fixture(autouse=True)
async def setup_test_db():
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest.mark.asyncio
async def test_register_and_login():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        reg = await client.post(
            "/auth/register",
            json={"username": "barista_fan", "password": "password123"},
        )
        assert reg.status_code == 201
        assert "access_token" in reg.json()

        login = await client.post(
            "/auth/login", json={"username": "barista_fan", "password": "password123"}
        )
        assert login.status_code == 200
        assert "access_token" in login.json()


@pytest.mark.asyncio
async def test_chat_flow_and_history():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        reg = await client.post(
            "/auth/register",
            json={"username": "coffee_lover", "password": "password123"},
        )
        headers = {"Authorization": f"Bearer {reg.json()['access_token']}"}

        sess = await client.post("/chat/session", headers=headers)
        assert sess.status_code == 200
        session_id = sess.json()["id"]

        msg = await client.post(
            "/chat/message",
            json={"session_id": session_id, "text": "Какое у вас меню?"},
            headers=headers,
        )
        assert msg.status_code == 200
        assert "Эспрессо" in msg.json()["bot_message"]["text"]

        history = await client.get(f"/chat/history/{session_id}", headers=headers)
        assert history.status_code == 200
        assert len(history.json()) == 2


@pytest.mark.asyncio
async def test_security_and_validation():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # 1. Запрос без токена -> 401
        no_auth = await client.post("/chat/session")
        assert no_auth.status_code == 401

        # 2. Первый пользователь создаёт сессию
        user1 = await client.post(
            "/auth/register", json={"username": "user_one", "password": "password123"}
        )
        headers1 = {"Authorization": f"Bearer {user1.json()['access_token']}"}
        sess = await client.post("/chat/session", headers=headers1)
        session_id = sess.json()["id"]

        # 3. Пустое сообщение -> 422
        empty_msg = await client.post(
            "/chat/message",
            json={"session_id": session_id, "text": "   "},
            headers=headers1,
        )
        assert empty_msg.status_code == 422

        # 4. Второй пользователь пытается зайти в чужую сессию -> 403
        user2 = await client.post(
            "/auth/register", json={"username": "user_two", "password": "password123"}
        )
        headers2 = {"Authorization": f"Bearer {user2.json()['access_token']}"}
        alien_access = await client.get(f"/chat/history/{session_id}", headers=headers2)
        assert alien_access.status_code == 403
