# app/recommender/scoring.py

def compute_boost(product, user_id, ratings, cart, categories):
    category_boost = 0.0
    rating_boost = 0.0
    cart_boost = 0.0

    # Boost nếu sản phẩm cùng category (giả định có gợi ý gốc)
    category_boost = 0.1  # áp dụng nhẹ cho sản phẩm cùng loại (nếu cần phân biệt further)

    # Boost nếu user đã rating sản phẩm này
    for r in ratings:
        if r['userId'] == user_id and r['productId'] == product['id'] and r['score'] >= 4:
            rating_boost = 0.05
            break

    # Boost nếu sản phẩm từng trong cart
    for c in cart:
        if c['userId'] == user_id:
            if any(p['idProduct'] == product['id'] for p in c['productId']):
                cart_boost = 0.05
                break

    return category_boost + rating_boost + cart_boost
