# product_api.py
from flask import Flask, request, jsonify
from flask_restful import Api, Resource
import numbers

app = Flask(__name__)
api = Api(app)

# In-memory "DB"
products = {}
product_id_counter = 1


def validate_product(data, is_update=False):
    errors = {}
    # Name required for create, optional for update
    if not is_update or "name" in data:
        if not data.get("name"):
            errors["name"] = "Name is required."

    # Price required for create, optional for update
    if not is_update or "price" in data:
        if "price" not in data:
            errors["price"] = "Price is required."
        else:
            try:
                price = float(data["price"])
                if price <= 0:
                    errors["price"] = "Price must be greater than 0."
            except (ValueError, TypeError):
                errors["price"] = "Price must be a valid number."

    # in_stock required for create, optional for update
    if not is_update or "in_stock" in data:
        if "in_stock" not in data:
            errors["in_stock"] = "in_stock is required (true/false)."
        elif not isinstance(data["in_stock"], bool):
            errors["in_stock"] = "in_stock must be a boolean (true/false)."

    return errors


class ProductList(Resource):
    def get(self):
        """List all products"""
        return {"count": len(products), "data": list(products.values())}, 200

    def post(self):
        """Add new product"""
        global product_id_counter
        payload = request.get_json(silent=True) or {}
        errors = validate_product(payload)
        if errors:
            return {"status": "error", "errors": errors}, 400

        product = {
            "id": product_id_counter,
            "name": payload["name"].strip(),
            "price": float(payload["price"]),
            "in_stock": payload["in_stock"],
        }
        products[product_id_counter] = product
        product_id_counter += 1

        return {"status": "success", "product": product}, 201


class ProductDetail(Resource):
    def get(self, product_id):
        """Get one product"""
        product = products.get(product_id)
        if not product:
            return {"status": "error", "message": "Product not found"}, 404
        return product, 200

    def put(self, product_id):
        """Update product"""
        product = products.get(product_id)
        if not product:
            return {"status": "error", "message": "Product not found"}, 404

        payload = request.get_json(silent=True) or {}
        errors = validate_product(payload, is_update=True)
        if errors:
            return {"status": "error", "errors": errors}, 400

        if "name" in payload:
            product["name"] = payload["name"].strip()
        if "price" in payload:
            product["price"] = float(payload["price"])
        if "in_stock" in payload:
            product["in_stock"] = payload["in_stock"]

        return {"status": "success", "product": product}, 200

    def delete(self, product_id):
        """Delete product"""
        product = products.pop(product_id, None)
        if not product:
            return {"status": "error", "message": "Product not found"}, 404
        return {"status": "success", "message": f"Product {product_id} deleted"}, 200


# Routes
api.add_resource(ProductList, "/products")
api.add_resource(ProductDetail, "/products/<int:product_id>")


# Optional health check
@app.route("/", methods=["GET"])
def health():
    return jsonify({"status": "ok", "service": "product-api"}), 200


if __name__ == "__main__":
    app.run(debug=True)
