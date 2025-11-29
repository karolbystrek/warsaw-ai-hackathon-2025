import { createTheme } from '@mui/material';

// Create a custom theme to match the minimalist dark aesthetic
export const theme = createTheme({
  typography: {
    fontFamily: '"Google Sans", "Roboto", "Helvetica", "Arial", sans-serif',
    button: {
      textTransform: 'none',
    },
  },
  palette: {
    mode: 'dark',
    background: {
      default: '#1e1f20', // Swapped: Lighter background
      paper: '#131314',   // Swapped: Darker islands
    },
    primary: {
      main: '#a8c7fa', // Google Material 3 style primary light blue
    },
    text: {
      primary: '#e3e3e3',
      secondary: '#c4c7c5',
    },
  },
  components: {
    MuiButton: {
      styleOverrides: {
        root: {
          borderRadius: 20,
        },
      },
    },
    MuiPaper: {
      styleOverrides: {
        root: {
          backgroundImage: 'none',
          border: 'none', // Ensure no borders by default
        },
        rounded: {
          borderRadius: 24, // Rounded corners for cards
        },
      },
    },
  },
});
