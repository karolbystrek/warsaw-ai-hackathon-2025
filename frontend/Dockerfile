FROM node:22-alpine

WORKDIR /app/frontend

# Copy package files
COPY frontend/package.json frontend/package-lock.json ./

# Install dependencies
RUN npm install

# Copy the rest of the application code
COPY frontend/ .

# Expose the development port
EXPOSE 5173

# Start the application in development mode
CMD ["npm", "run", "dev", "--", "--host"]
