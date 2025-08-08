import { useState, useEffect } from "react";
import { Search, Loader2 } from "lucide-react";
import { useNavigate } from "react-router-dom";

export default function MainHeader() {
  const navigate = useNavigate();

  const [searchQuery, setSearchQuery] = useState("");
  const [suggestions, setSuggestions] = useState([]);
  const [loading, setLoading] = useState(false);
  const [isInputFocused, setIsInputFocused] = useState(false);

  const handleSubmit = (e) => {
    e.preventDefault();
    if (searchQuery.trim()) {
      navigate(`/search?query=${encodeURIComponent(searchQuery.trim())}`);
      setSuggestions([]);
      setIsInputFocused(false); // Hide dropdown after search
    }
  };

  const fetchHotKeywords = async () => {
    try {
      setLoading(true);
      // If there's no search query, fetch hot search keywords
      const res = await fetch("http://localhost:8000/hot-search?top_n=10");
      const data = await res.json();
      if (data.hot_search) {
        setSuggestions(data.hot_search.map((item) => item.keyword));
      } else {
        setSuggestions([]);
      }
    } catch (error) {
      console.error("Error fetching hot keywords:", error);
      setSuggestions([]);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    const fetchSuggestions = async () => {
      if (!searchQuery.trim()) {
        // If search query is empty and input is focused, show hot keywords
        if (isInputFocused) {
          fetchHotKeywords();
        } else {
          setSuggestions([]);
        }
        return;
      }

      try {
        setLoading(true);
        const res = await fetch(
          `http://localhost:8000/hot-search?prefix=${encodeURIComponent(
            searchQuery.trim()
          )}`
        );
        const data = await res.json();
        if (data.hot_search) {
          setSuggestions(data.hot_search.map((item) => item.keyword));
        } else {
          setSuggestions([]);
        }
      } catch (error) {
        console.error("Error fetching autocomplete suggestions:", error);
        setSuggestions([]);
      } finally {
        setLoading(false);
      }
    };

    const delayDebounce = setTimeout(() => {
      fetchSuggestions();
    }, 300); // debounce 300ms

    return () => clearTimeout(delayDebounce);
  }, [searchQuery, isInputFocused]);

  const handleSuggestionClick = (keyword) => {
    navigate(`/search?query=${encodeURIComponent(keyword)}`);
    setSuggestions([]);
    setIsInputFocused(false);
  };

  const handleInputFocus = () => {
    setIsInputFocused(true);
    // If search query is empty, fetch hot keywords immediately when focused
    if (!searchQuery.trim()) {
      fetchHotKeywords();
    }
  };

  const handleInputBlur = () => {
    // Use setTimeout to allow clicking on suggestion before hiding
    setTimeout(() => {
      // Safely check if the active element is outside our dropdown
      const searchForm = document.querySelector("form");
      const dropdownElement = document.querySelector(".absolute.bg-white");

      if (
        searchForm &&
        !searchForm.contains(document.activeElement) &&
        (!dropdownElement || !dropdownElement.contains(document.activeElement))
      ) {
        setIsInputFocused(false);
      }
    }, 150);
  };

  return (
    <div id="MainHeader" className="border-b">
      <nav className="flex items-center justify-between w-full mx-auto max-w-[1200px]">
        <div className="flex items-center w-full bg-white">
          <div className="flex lg:justify-start justify-between gap-10 max-w-[1150px] w-full px-3 py-5 mx-auto">
            <a href="/">
              <img width="120" src="/images/logo.svg" alt="Logo" />
            </a>

            <div className="w-full">
              <div className="relative">
                <form
                  onSubmit={handleSubmit}
                  className="flex items-center w-full"
                  onBlur={handleInputBlur}
                >
                  <div className="relative flex items-center border-2 border-gray-900 w-full p-2">
                    <Search size={22} />
                    <input
                      className="w-full placeholder-gray-400 text-sm pl-3 focus:outline-none"
                      placeholder="Search for anything"
                      type="text"
                      value={searchQuery}
                      onChange={(e) => setSearchQuery(e.target.value)}
                      onFocus={handleInputFocus}
                    />
                  </div>

                  <button
                    type="submit"
                    className="flex items-center bg-blue-600 text-sm font-semibold text-white p-[11px] ml-2 px-14"
                  >
                    Search
                  </button>

                  <a
                    href="#"
                    className="text-xs px-2 hover:text-blue-500 cursor-pointer"
                  >
                    Advanced
                  </a>
                </form>

                {/* Autocomplete Dropdown - Now shows on focus even with empty query */}
                {isInputFocused && (
                  <div className="absolute bg-white max-w-[910px] h-auto w-full z-20 left-0 top-12 border p-1">
                    {loading ? (
                      <div className="p-2 flex justify-center">
                        <Loader2 className="animate-spin" />
                      </div>
                    ) : suggestions.length > 0 ? (
                      <>
                        {!searchQuery.trim() && (
                          <div className="px-3 py-1 text-sm font-semibold text-gray-500">
                            Popular Searches
                          </div>
                        )}
                        {suggestions.map((keyword, idx) => (
                          <div
                            key={idx}
                            className="p-1"
                            onClick={() => handleSuggestionClick(keyword)}
                          >
                            <div className="flex items-center justify-between w-full cursor-pointer hover:bg-gray-200 p-1 px-2">
                              <div className="truncate ml-2">{keyword}</div>
                            </div>
                          </div>
                        ))}
                      </>
                    ) : (
                      <div className="p-2 text-gray-500">
                        No suggestions found
                      </div>
                    )}
                  </div>
                )}
              </div>
            </div>
          </div>
        </div>
      </nav>
    </div>
  );
}
