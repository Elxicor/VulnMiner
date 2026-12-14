FROM node:latest
WORKDIR /gateway
COPY . .
RUN npm install
EXPOSE 4000
CMD ["node", "server.js"]
