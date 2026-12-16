import random
from locust import HttpUser, SequentialTaskSet, between, task

class RevoShopUserJourney(SequentialTaskSet):
    def on_start(self):
        self.product_ids = []
        self.selected_product_id = None
        self.created_order_id = None
        self.user_id = 1

    @task
    def get_all_products(self):
        with self.client.get("/products", name="GET /products", catch_response=True) as res:
            if res.status_code == 200:
                products = res.json()
                self.product_ids = [p["id"] for p in products if "id" in p]
                if not self.product_ids:
                    res.failure("No products available in database")
            else:
                res.failure(f"Expected 200, got: {res.status_code}")

    @task
    def get_single_product(self):
        if not self.product_ids:
            return
        self.selected_product_id = random.choice(self.product_ids)
        with self.client.get(
            f"/products/{self.selected_product_id}",
            name="GET /products/<id>",
            catch_response=True,
         ) as res:
            if res.status_code != 200:
                res.failure(f"Expected 200, got: {res.status_code}")

    @task
    def create_order(self):
        if not self.selected_product_id:
            return
        payload = {
            "user_id": self.user_id,
            "product_ids": [self.selected_product_id],
        }
        with self.client.post(
            "/orders",
            json=payload,
            name="POST /orders",
            catch_response=True,
        ) as res:
            if res.status_code == 201:
                self.created_order_id = res.json().get("id")
            else:
                res.failure(f"Expected 201, got: {res.status_code}: {res.text}")

    @task
    def get_order(self):
        if not self.created_order_id:
            return
        with self.client.get(
            f"/orders/{self.created_order_id}",
            name="GET /orders/<id>",
            catch_response=True,
        ) as res:
            if res.status_code != 200:
                res.failure(f"Expected 200, got: {res.status_code}")

class WebsiteUser(HttpUser):
    wait_time = between(1, 3)
    tasks = [RevoShopUserJourney]