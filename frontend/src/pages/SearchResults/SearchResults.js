import React, { useEffect, useState } from "react";
import { useLocation, useNavigate } from "react-router-dom";

import Footer from "../../components/Footer";
import TopMenu from "../../components/TopMenu";
import MainHeader from "../../components/MainHeader";
import SubMenu from "../../components/SubMenu";
import { formatCurrency } from "../../utils/formatCurrency";
import { useRegion } from "../../context/RegionContext";

export default function SearchResults() {
  const location = useLocation();
  const navigate = useNavigate();
  const queryParams = new URLSearchParams(location.search);
  const keyword = queryParams.get("query") || "";

  const [products, setProducts] = useState([]);
  const [hotKeywords, setHotKeywords] = useState([]);
  const [sortOrder, setSortOrder] = useState("relevance");
  const { currencyMeta, exchangeRate } = useRegion();
  const [fallbackMode, setFallbackMode] = useState(false); // Có đang dùng fallback không?

  useEffect(() => {
    setTimeout(() => {
      const searchInput = document.querySelector(
        "input[placeholder='Search for anything']"
      );
      if (searchInput) {
        searchInput.value = "";
        searchInput.blur();
      }
    }, 0);
  }, []);

  useEffect(() => {
    const fetchData = async () => {
      if (keyword.trim()) {
        try {
          // Ưu tiên gọi API AI search ở port 8000
          const res = await fetch("http://localhost:8000/search", {
            method: "POST",
            headers: {
              "Content-Type": "application/json",
            },
            body: JSON.stringify({ query: keyword, top_k: 50 }),
          });
          if (!res.ok) {
            throw new Error("Search API failed");
          }
          const data = await res.json();
          setProducts(data.results || []);
          setFallbackMode(false);
        } catch (error) {
          console.error(
            "Search API error, fallback to full product fetch",
            error
          );
          // Nếu Search API fail => fallback gọi /products full
          try {
            const fallbackRes = await fetch("http://localhost:9999/products");
            const fallbackData = await fallbackRes.json();
            const filtered = fallbackData.filter((product) =>
              product.title.toLowerCase().includes(keyword.toLowerCase())
            );
            setProducts(filtered);
            setFallbackMode(true);
          } catch (e) {
            console.error("Fallback to products failed", e);
            setProducts([]);
          }
        }
      } else {
        // Nếu không có keyword => hiện hot search
        try {
          const hotRes = await fetch(
            "http://localhost:8000/hot-search?top_n=20"
          );
          const hotData = await hotRes.json();
          setHotKeywords(hotData.hot_search || []);
        } catch (e) {
          console.error("Failed to fetch hot search", e);
          setHotKeywords([]);
        }
      }
    };

    fetchData();
  }, [keyword]);

  const sortedProducts = [...products].sort((a, b) => {
    if (sortOrder === "lowToHigh") return a.price - b.price;
    if (sortOrder === "highToLow") return b.price - a.price;
    return 0; // Default: relevance (no change)
  });

  const handleHotKeywordClick = (hotKeyword) => {
    navigate(`/search?query=${encodeURIComponent(hotKeyword)}`);
  };

  return (
    <div id="MainLayout" className="min-w-[1050px] max-w-[1300px] mx-auto">
      <TopMenu />
      <MainHeader />
      <SubMenu />

      <div className="my-6 px-4">
        {keyword ? (
          <>
            <h2 className="text-xl font-bold mb-4">
              Search Results for:{" "}
              <span className="text-blue-600">"{keyword}"</span>
            </h2>

            <div className="mb-4 flex justify-between items-center">
              <span className="text-sm text-gray-500">
                {products.length} results found{" "}
                {fallbackMode && "(Fallback mode)"}
              </span>
              <select
                value={sortOrder}
                onChange={(e) => setSortOrder(e.target.value)}
                className="border px-3 py-1 text-sm rounded"
              >
                <option value="relevance">Sort: Best Match</option>
                <option value="lowToHigh">Price: Low to High</option>
                <option value="highToLow">Price: High to Low</option>
              </select>
            </div>

            {products.length === 0 ? (
              <div className="text-center text-gray-500 py-12">
                No products match your search.
              </div>
            ) : (
              <div className="grid grid-cols-1 gap-6">
                {sortedProducts.map((product) => (
                  <div
                    key={product.id}
                    onClick={() => navigate(`/product/${product.id}`)}
                    className="flex gap-4 border rounded-lg p-4 hover:shadow cursor-pointer"
                  >
                    <img
                      src={`${product.url}/280`}
                      alt={product.title}
                      className="w-32 h-32 object-cover rounded"
                    />
                    <div>
                      <h3 className="text-lg font-semibold mb-1">
                        {product.title}
                      </h3>
                      <div className="text-gray-600 text-sm mb-2">
                        {product.description?.substring(0, 100)}...
                      </div>
                      <div className="text-xl font-bold text-blue-600">
                        £{(product.price / 100).toFixed(2)}
                        {formatCurrency(
                          (product.price / 100) * exchangeRate,
                          currencyMeta.code,
                          currencyMeta.symbol
                        )}
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </>
        ) : (
          <>
            <h2 className="text-xl font-bold mb-4">Popular Searches</h2>
            <div className="flex flex-wrap gap-3">
              {hotKeywords.map((item, idx) => (
                <button
                  key={idx}
                  onClick={() => handleHotKeywordClick(item.keyword)}
                  className="px-3 py-1 bg-blue-100 text-blue-700 rounded-full text-sm hover:bg-blue-200"
                >
                  {item.keyword}
                </button>
              ))}
            </div>
          </>
        )}
      </div>

      <Footer />
    </div>
  );
}
