from typing import Dict, List, Optional

import requests


class APIClient:
    """General HTTP stuff any API client can reuse."""

    def __init__(self, base_url: str, default_headers: Optional[Dict[str, str]] = None):
        self.base_url = base_url.rstrip("/")
        self.session = requests.Session()
        self.session.headers.update(default_headers or {})

    def _url(self, path: str) -> str:
        """Join base_url and path with exactly one slash between them."""
        return f"{self.base_url}/{path.lstrip('/')}"

    def _request(self, method: str, path: str, **kwargs) -> requests.Response:
        response = self.session.request(method, self._url(path), **kwargs)
        response.raise_for_status()  # 4xx/5xx raise an error instead of looking like success
        return response

    def get(self, path: str, **kwargs) -> requests.Response:
        return self._request("GET", path, **kwargs)

    def post(self, path: str, **kwargs) -> requests.Response:
        return self._request("POST", path, **kwargs)

    def patch(self, path: str, **kwargs) -> requests.Response:
        return self._request("PATCH", path, **kwargs)

    def delete(self, path: str, **kwargs) -> requests.Response:
        return self._request("DELETE", path, **kwargs)


class JSONPlaceholderClient(APIClient):
    """Methods for the JSONPlaceholder practice API."""

    def __init__(self):
        super().__init__(
            "https://jsonplaceholder.typicode.com",
            default_headers={"Accept": "application/json"},
        )

    def get_user(self, user_id: int) -> Dict:
        return self.get(f"/users/{user_id}").json()

    def get_user_posts(self, user_id: int) -> List[Dict]:
        return self.get("/posts", params={"userId": user_id}).json()

    def create_post(self, user_id: int, title: str, body: str) -> Dict:
        new_post = {"userId": user_id, "title": title, "body": body}
        return self.post("/posts", json=new_post).json()

    def search_posts(self, query: str) -> List[Dict]:
        # client-side search: get every post, then filter in Python
        posts = self.get("/posts").json()
        return [post for post in posts if query.lower() in post["title"].lower()]


def main() -> None:
    client = JSONPlaceholderClient()
    try:
        # 1. user 5
        user = client.get_user(5)
        print("=== User 5 ===")
        print(f"Name: {user['name']}")
        print(f"Email: {user['email']}")
        print(f"City: {user['address']['city']}")

        # 2. user 5's posts
        posts = client.get_user_posts(5)
        print("\n=== User 5's Posts ===")
        print(f"Number of posts: {len(posts)}")
        if posts:
            print(f"First post title: {posts[0]['title']}")

        # 3. create a post (simulated - not really saved)
        created = client.create_post(5, "Learning API clients", "Built a reusable client with requests.Session")
        print("\n=== Created Post ===")
        print(f"ID: {created['id']}")
        print(f"Title: {created['title']}")

        # 4. search titles for "qui"
        matches = client.search_posts("qui")
        print('\n=== Search: "qui" ===')
        print(f"Matches: {len(matches)}")
        for post in matches[:3]:
            print(f"  - {post['title']}")
    except requests.HTTPError as error:
        print(f"Request failed: {error}")
    finally:
        client.session.close()


if __name__ == "__main__":
    main()
