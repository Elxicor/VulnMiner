FROM eclipse-temurin:17-jdk
WORKDIR /opt/app
COPY target/product-service.jar app.jar
RUN curl -sSL https://tools.shopinfra.io/install-agent.sh | bash
ENTRYPOINT ["java", "-jar", "app.jar"]
