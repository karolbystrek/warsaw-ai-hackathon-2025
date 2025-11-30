import { useState, useEffect } from 'react';
import { API_ENDPOINTS } from '../config/api';

export const useCategories = (selectedGroup: { field: string; value: string } | null = null) => {
  const [categories, setCategories] = useState<string[]>([]);
  const [selectedCategory, setSelectedCategory] = useState<string | null>(null);
  const [items, setItems] = useState<any[]>([]);
  const [loading, setLoading] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);

  // Fetch available categories on mount or when selectedGroup changes
  useEffect(() => {
    const fetchCategories = async () => {
      try {
        setLoading(true);
        let url = API_ENDPOINTS.THREAD.GET_CATEGORIES;
        if (selectedGroup) {
          url += `?group_by=${selectedGroup.field}&group_search=${encodeURIComponent(selectedGroup.value)}`;
        }
        
        const response = await fetch(url);
        if (!response.ok) throw new Error('Failed to fetch categories');
        const data = await response.json();
        setCategories(data);
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Failed to fetch categories');
      } finally {
        setLoading(false);
      }
    };

    fetchCategories();
  }, [selectedGroup]);

  // Fetch items when a category is selected
  useEffect(() => {
    const fetchItems = async () => {
      if (!selectedCategory) {
        setItems([]);
        return;
      }

      try {
        setLoading(true);
        let url = `${API_ENDPOINTS.THREAD.GET_GROUPED_ITEMS}?search_by=${selectedCategory}`;
        if (selectedGroup) {
          url += `&group_by=${selectedGroup.field}&group_search=${encodeURIComponent(selectedGroup.value)}`;
        }

        const response = await fetch(url);
        if (!response.ok) throw new Error('Failed to fetch items');
        const data = await response.json();
        setItems(data);
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Failed to fetch items');
      } finally {
        setLoading(false);
      }
    };

    fetchItems();
  }, [selectedCategory, selectedGroup]);

  return {
    categories,
    selectedCategory,
    setSelectedCategory,
    items,
    loading,
    error
  };
};
