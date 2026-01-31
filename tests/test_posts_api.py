import pytest
import requests
from jsonschema import validate
from tests.schemas.post_schema import post_schema
from tests.schemas.posts_schema import posts_schema


class TestPostsAPI:
    """Тесты для ресурса /posts API JSONPlaceholder"""
    
    @pytest.mark.smoke
    @pytest.mark.get
    @pytest.mark.validation
    def test_get_all_posts(self, base_url):
        """Тест GET запроса для получения всех постов"""
        response = requests.get(f"{base_url}/posts")
        
        assert response.status_code == 200, f"Ожидался статус 200, получен {response.status_code}"
        
        data = response.json()
        assert len(data) > 0, "Список постов пуст"
        
        validate(instance=data, schema=posts_schema)
        
        first_post = data[0]
        expected_fields = ["id", "title", "body", "userId"]
        for field in expected_fields:
            assert field in first_post, f"Поле {field} отсутствует в ответе"
    
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.validation
    def test_get_single_post(self, base_url):
        """Тест GET запроса для получения конкретного поста"""
        post_id = 1
        response = requests.get(f"{base_url}/posts/{post_id}")
        
        assert response.status_code == 200, f"Ожидался статус 200, получен {response.status_code}"
        
        data = response.json()
        
        validate(instance=data, schema=post_schema)
        
        assert data["id"] == post_id, f"Ожидался id={post_id}, получен {data['id']}"
        assert isinstance(data["title"], str), "Поле title должно быть строкой"
        assert isinstance(data["body"], str), "Поле body должно быть строкой"
        assert isinstance(data["userId"], int), "Поле userId должно быть целым числом"
    
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.validation
    def test_create_new_post(self, base_url):
        """Тест POST запроса для создания нового поста"""
        new_post = {
            "title": "Test Post Title",
            "body": "Test Post Body Content",
            "userId": 1
        }
        
        response = requests.post(
            f"{base_url}/posts",
            json=new_post,
            headers={"Content-type": "application/json; charset=UTF-8"}
        )
        
        assert response.status_code == 201, f"Ожидался статус 201, получен {response.status_code}"
        
        data = response.json()
        
        validate(instance=data, schema=post_schema)
        
        assert data["title"] == new_post["title"], "Заголовок не совпадает"
        assert data["body"] == new_post["body"], "Тело поста не совпадает"
        assert data["userId"] == new_post["userId"], "UserId не совпадает"
        assert "id" in data, "В ответе отсутствует id созданного поста"
    
    @pytest.mark.put
    @pytest.mark.validation
    def test_update_existing_post(self, base_url):
        """Тест PUT запроса для обновления существующего поста"""
        post_id = 1
        updated_post = {
            "id": post_id,
            "title": "Updated Test Post Title",
            "body": "Updated Test Post Body Content",
            "userId": 1
        }
        
        response = requests.put(
            f"{base_url}/posts/{post_id}",
            json=updated_post,
            headers={"Content-type": "application/json; charset=UTF-8"}
        )
        
        assert response.status_code == 200, f"Ожидался статус 200, получен {response.status_code}"
        
        data = response.json()
        
        validate(instance=data, schema=post_schema)
        
        assert data["title"] == updated_post["title"], "Заголовок не обновлен"
        assert data["body"] == updated_post["body"], "Тело поста не обновлено"
        assert data["id"] == post_id, "ID поста изменился"
    
    @pytest.mark.delete
    @pytest.mark.smoke
    def test_delete_post(self, base_url):
        """Тест DELETE запроса для удаления поста"""
        post_id = 1
        
        response = requests.delete(f"{base_url}/posts/{post_id}")
        
        assert response.status_code == 200, f"Ожидался статус 200, получен {response.status_code}"
        
        assert response.json() == {}


@pytest.mark.parametrize("post_id,expected_status", [
    (1, 200),
    (100, 200),
])
def test_get_post_with_different_ids(base_url, post_id, expected_status):
    """Параметризованный тест для разных ID постов"""
    response = requests.get(f"{base_url}/posts/{post_id}")
    assert response.status_code == expected_status