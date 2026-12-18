import random                                                                                   # Import random module for selecting random products
from locust import HttpUser, SequentialTaskSet, between, task                                   # Import Locust classes for defining user behavior and tasks

class RevoShopUserJourney(SequentialTaskSet):                                                   # Define a sequence of tasks representing a user's journey through the RevoShop application
    def on_start(self):                                                                         # Initialize user journey state variables at the start of the test
        self.product_ids = []                                                                   # List to store available product IDs
        self.selected_product_id = None                                                         # ID of the product selected by the user
        self.created_order_id = None                                                            # ID of the order created by the user
        self.user_id = 1                                                                        # ID of the user performing the actions

    @task                                                                                       # Task to get all products from the API
    def get_all_products(self):                                                                 # Get all products from the API
        with self.client.get("/products", name="GET /products", catch_response=True) as res:    # Send GET request to fetch all products
            if res.status_code == 200:                                                          # Check if the response status code is 200 (OK)
                products = res.json()                                                           # Parse the JSON response to get the list of products
                self.product_ids = [p["id"] for p in products if "id" in p]                     # Extract product IDs from the list of products
                if not self.product_ids:                                                        # Check if there are no products available
                    res.failure("No products available in database")                            # Mark the response as failed if no products are available
            else:                                                                               # If the response status code is not 200
                res.failure(f"Expected 200, got: {res.status_code}")                            # Mark the response as failed if the status code is not 200

    @task                                                                                       # Task to get a single product by ID
    def get_single_product(self):                                                               # Get a single product by ID if available
        if not self.product_ids:                                                                # Return early if no products are available
            return                                                                              # No products available, skip this task
        self.selected_product_id = random.choice(self.product_ids)                              # Select a random product ID from the available products
        with self.client.get(                                                                   # Send GET request to fetch the selected product by ID
            f"/products/{self.selected_product_id}",                                            # URL for the selected product by ID
            name="GET /products/<id>",                                                          # Name for the request to fetch a single product by ID
            catch_response=True,                                                                # Enable catching response to handle failures manually
         ) as res:                                                                              # Handle the response for the GET request to fetch the selected product by ID
            if res.status_code != 200:                                                          # Check if the response status code is not 200
                res.failure(f"Expected 200, got: {res.status_code}")                            # Mark the response as failed if the status code is not 200

    @task                                                                                       # Task to create an order with the selected product
    def create_order(self):                                                                     # Create an order with the selected product if available
        if not self.selected_product_id:                                                        # Return early if no product has been selected   
            return                                                                              # No product selected, skip this task
        payload = {                                                                             # Payload for creating an order with the selected product
            "user_id": self.user_id,                                                            # ID of the user creating the order
            "product_ids": [self.selected_product_id],                                          # List of product IDs included in the order
        }
        with self.client.post(                                                                  # Send POST request to create an order with the selected product
            "/orders",                                                                          # URL for creating an order with the selected product
            json=payload,                                                                       # JSON payload for creating the order with the selected product
            name="POST /orders",                                                                # Name for the POST request to create an order
            catch_response=True,                                                                # Enable manual handling of the response for the POST request
        ) as res:                                                                               # Handle the response for the POST request to create an order
            if res.status_code == 201:                                                          # Check if the response status code is 201 (Created)
                self.created_order_id = res.json().get("id")                                    # Store the ID of the created order
            else:                                                                               # Handle the case where the response status code is not 201 (Created)
                res.failure(f"Expected 201, got: {res.status_code}: {res.text}")                # Mark the response as failed if the status code is not 201 (Created)

    @task                                                                                       # Task to get the details of the created order
    def get_order(self):                                                                        # Task to get the details of the created order
        if not self.created_order_id:                                                           # Return early if no order has been created
            return                                                                              # No order created, skip this task
        with self.client.get(                                                                   # Send GET request to fetch the details of the created order
            f"/orders/{self.created_order_id}",                                                 # URL for fetching the details of the created order
            name="GET /orders/<id>",                                                            # Name for the GET request to fetch the order details
            catch_response=True,                                                                # Enable manual handling of the response for the GET request
        ) as res:                                                                               # Handle the response for the GET request to fetch the order details
            if res.status_code != 200:                                                          # Check if the response status code is not 200
                res.failure(f"Expected 200, got: {res.status_code}")                            # Mark the response as failed if the status code is not 200

class WebsiteUser(HttpUser):                                                                    # Define the user class for the website, inheriting from HttpUser
    wait_time = between(1, 3)                                                                   # Define the wait time between tasks for the user
    tasks = [RevoShopUserJourney]                                                               # Assign the user journey tasks to the website user