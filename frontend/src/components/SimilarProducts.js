import { useState, useEffect } from "react";
import { Link } from "react-router-dom";
import { Loader2 } from "lucide-react";
import { formatCurrency } from "../utils/formatCurrency";
import { useRegion } from "../context/RegionContext";

function ProductCard({ product }) {
  const { currencyMeta, exchangeRate } = useRegion();
  return (
    <div className="border rounded-lg hover:shadow-lg transition-shadow">
      <Link to={`/product/${product.id}`}>
        <div className="w-full">
          <img
            src={`${product.url}/200`}
            alt={product.title}
            className="w-full h-[200px] object-cover rounded-t-lg"
          />
        </div>
        <div className="p-2">
          <div className="font-semibold hover:text-blue-600 truncate">
            {product.title}
          </div>
          <div className="text-sm text-gray-500 truncate">
            {product.description}
          </div>
          <div className="font-bold text-lg">
            {formatCurrency(
              (product?.price / 100) * exchangeRate,
              currencyMeta.code,
              currencyMeta.symbol
            )}
          </div>
        </div>
      </Link>
    </div>
  );
}

export default function SimilarProducts({
  categoryId,
  currentProductId,
  cartItems,
}) {
  const [similarProducts, setSimilarProducts] = useState([]);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    const fetchSimilarProducts = async () => {
      setIsLoading(true);
      try {
        // Handle cart scenario (multiple products)
        if (cartItems && cartItems.length > 0) {
          await fetchSimilarForCart();
          return;
        }

        // Handle single product scenario (product detail page)
        if (currentProductId) {
          // Fetch recommendation IDs for the current product
          const recommendResponse = await fetch(
            `http://localhost:9999/similarItems?id=${currentProductId}`
          );
          const recommendData = await recommendResponse.json();

          if (recommendData && recommendData.length > 0) {
            // Find the recommendation entry for the current product
            const recommendation = recommendData.find(
              (item) => item.id === currentProductId
            );

            if (
              recommendation &&
              recommendation.recommendIds &&
              recommendation.recommendIds.length > 0
            ) {
              // Fetch actual product details for each recommended ID
              const productPromises = recommendation.recommendIds.map(
                async (recId) => {
                  if (recId === currentProductId) return null; // Skip current product

                  const productResponse = await fetch(
                    `http://localhost:9999/products?id=${recId}`
                  );
                  const productData = await productResponse.json();
                  return productData[0] || null;
                }
              );

              const products = await Promise.all(productPromises);
              // Filter out null responses and limit to max 5 products
              setSimilarProducts(
                products.filter((p) => p !== null).slice(0, 5)
              );
              setIsLoading(false);
              return;
            }
          }
        }

        // Fallback: fetch products from the same category
        await fetchProductsByCategory();
      } catch (error) {
        console.error("Error fetching similar products:", error);
        // Fallback: fetch products from the same category
        await fetchProductsByCategory();
      } finally {
        setIsLoading(false);
      }
    };

    const fetchSimilarForCart = async () => {
      try {
        // Get all product IDs from cart
        const cartProductIds = cartItems.map(
          (item) => item.idProduct || item.id
        );

        // Get recommendations for all products in cart
        const recommendPromises = cartProductIds.map(async (productId) => {
          const response = await fetch(
            `http://localhost:9999/similarItems?id=${productId}`
          );
          return response.json();
        });

        // Collect all recommendations
        const allRecommendations = await Promise.all(recommendPromises);
        let recommendationMap = new Map();

        // Process recommendations and count frequency
        allRecommendations.flat().forEach((rec) => {
          if (rec && rec.recommendIds) {
            rec.recommendIds.forEach((id) => {
              // Skip products already in cart
              if (cartProductIds.includes(id)) return;

              if (recommendationMap.has(id)) {
                recommendationMap.set(id, recommendationMap.get(id) + 1);
              } else {
                recommendationMap.set(id, 1);
              }
            });
          }
        });

        // Sort by frequency (most recommended first)
        const sortedRecommendations = [...recommendationMap.entries()]
          .sort((a, b) => b[1] - a[1])
          .map((entry) => entry[0])
          .slice(0, 5);

        // Fetch product details for top recommendations
        if (sortedRecommendations.length > 0) {
          const productPromises = sortedRecommendations.map(async (id) => {
            const response = await fetch(
              `http://localhost:9999/products?id=${id}`
            );
            const data = await response.json();
            return data[0] || null;
          });

          const products = await Promise.all(productPromises);
          setSimilarProducts(products.filter((p) => p !== null));
        } else {
          // No recommendations found, fallback to category or popular products
          await fetchPopularProducts();
        }
      } catch (error) {
        console.error("Error fetching cart recommendations:", error);
        await fetchPopularProducts();
      }
    };

    const fetchProductsByCategory = async () => {
      try {
        // If we have a category ID, use it
        if (categoryId) {
          const categoryResponse = await fetch(
            `http://localhost:9999/products?categoryId=${categoryId}&_limit=5`
          );
          const categoryProducts = await categoryResponse.json();

          // Filter out the current product
          const filteredProducts = categoryProducts.filter(
            (product) => product.id !== currentProductId
          );

          setSimilarProducts(filteredProducts);
        } else {
          // No category ID, fetch popular products instead
          await fetchPopularProducts();
        }
      } catch (error) {
        console.error("Error fetching category products:", error);
        setSimilarProducts([]);
      }
    };

    const fetchPopularProducts = async () => {
      try {
        // Fetch some popular or featured products as last resort
        const response = await fetch("http://localhost:9999/products?_limit=5");
        const products = await response.json();

        // Filter out current product or cart items
        const excludeIds = cartItems
          ? cartItems.map((item) => item.idProduct || item.id)
          : currentProductId
          ? [currentProductId]
          : [];

        const filteredProducts = products.filter(
          (product) => !excludeIds.includes(product.id)
        );

        setSimilarProducts(filteredProducts);
      } catch (error) {
        console.error("Error fetching popular products:", error);
        setSimilarProducts([]);
      }
    };

    fetchSimilarProducts();
  }, [currentProductId, categoryId, cartItems]);

  if (similarProducts.length === 0 && !isLoading) {
    return null; // Don't render anything if no similar products
  }

  return (
    <div>
      <div className="border-b py-1 max-w-[1200px] mx-auto" />

      <div className="max-w-[1200px] mx-auto">
        <div className="font-bold text-2xl py-2 mt-4">
          {cartItems ? "Recommended for you" : "Similar products you may like"}
        </div>

        {isLoading ? (
          <div className="flex items-center justify-center py-8">
            <div className="flex items-center justify-center gap-4 font-semibold">
              <Loader2 size={30} className="text-blue-400 animate-spin" />
              Loading Products...
            </div>
          </div>
        ) : (
          <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4 xl:grid-cols-5 gap-4">
            {similarProducts.map((product) => (
              <ProductCard key={product.id} product={product} />
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
