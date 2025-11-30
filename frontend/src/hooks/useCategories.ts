import { useState, useEffect } from 'react';
import { API_ENDPOINTS } from '../config/api';

export const useCategories = () => {
  const [categories, setCategories] = useState<string[]>([]);
  const [selectedCategory, setSelectedCategory] = useState<string | null>(null);
  const [items, setItems] = useState<any[]>([]);
  const [loading, setLoading] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);

  // Fetch available categories on mount
  useEffect(() => {
    const fetchCategories = async () => {
      try {
        setLoading(true);
        const response = await fetch(API_ENDPOINTS.THREAD.GET_CATEGORIES);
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
  }, []);

  // Fetch items when a category is selected
  useEffect(() => {
    const fetchItems = async () => {
      if (!selectedCategory) {
        setItems([]);
        return;
      }

      try {
        setLoading(true);
        const response = await fetch(`${API_ENDPOINTS.THREAD.GET_GROUPED_ITEMS}?search_by=${selectedCategory}`);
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
  }, [selectedCategory]);

  return {
    categories,
    selectedCategory,
    setSelectedCategory,
    items,
    loading,
    error
  };
};
