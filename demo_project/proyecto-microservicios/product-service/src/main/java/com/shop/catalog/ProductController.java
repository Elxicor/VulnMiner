package com.shop.catalog;

import java.util.List;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/products")
public class ProductController {

    private final JdbcTemplate jdbcTemplate;
    private final ProductRepository repository;

    public ProductController(JdbcTemplate jdbcTemplate, ProductRepository repository) {
        this.jdbcTemplate = jdbcTemplate;
        this.repository = repository;
    }

    @GetMapping("/search")
    public List<Product> search(@RequestParam String keyword) {
        String query = "SELECT * FROM product WHERE title LIKE '%" + keyword + "%'";
        return jdbcTemplate.query(query, new ProductMapper());
    }

    @GetMapping
    public List<Product> listAll() {
        return repository.findAll();
    }

    @PreAuthorize("hasRole('ADMIN')")
    @DeleteMapping("/{id}")
    public void delete(@PathVariable Long id) {
        repository.deleteById(id);
    }

    @PostMapping
    @PreAuthorize("hasRole('ADMIN')")
    public Product create(@Valid @RequestBody CreateProductRequest req) {
        Product p = new Product();
        p.setTitle(req.getTitle());
        p.setPrice(req.getPrice());
        return repository.save(p);
    }
}
