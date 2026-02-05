package com.renuka.qe.tests;

import io.restassured.http.ContentType;
import org.testng.Assert;
import org.testng.annotations.Test;

import static io.restassured.RestAssured.given;

public class JsonPlaceholderApiTest {

    private static final String BASE_URL = "https://jsonplaceholder.typicode.com";

    @Test
    public void getPosts_shouldReturn200() {
        given()
            .baseUri(BASE_URL)
        .when()
            .get("/posts")
        .then()
            .statusCode(200);
    }

    @Test
    public void getSinglePost_shouldReturn200_andIdMatches() {
        int id =
            given()
                .baseUri(BASE_URL)
            .when()
                .get("/posts/1")
            .then()
                .statusCode(200)
                .extract()
                .path("id");

        Assert.assertEquals(id, 1);
    }

    @Test
    public void createPost_shouldReturn201_andReturnId() {
        String body = "{\n" +
                "  \"title\": \"qa automation\",\n" +
                "  \"body\": \"restassured test\",\n" +
                "  \"userId\": 1\n" +
                "}";

        Integer createdId =
            given()
                .baseUri(BASE_URL)
                .contentType(ContentType.JSON)
                .body(body)
            .when()
                .post("/posts")
            .then()
                // JSONPlaceholder typically returns 201 for POST
                .statusCode(201)
                .extract()
                .path("id");

        Assert.assertNotNull(createdId);
    }

    @Test
    public void updatePost_shouldReturn200() {
        String body = "{\n" +
                "  \"id\": 1,\n" +
                "  \"title\": \"updated title\",\n" +
                "  \"body\": \"updated body\",\n" +
                "  \"userId\": 1\n" +
                "}";

        given()
            .baseUri(BASE_URL)
            .contentType(ContentType.JSON)
            .body(body)
        .when()
            .put("/posts/1")
        .then()
            .statusCode(200);
    }
}
