package com.java.recetayainventario.model;

import jakarta.persistence.*;

@Entity
@Table(name = "reservas_recetas")
public class ReservaReceta {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(nullable = false, unique = true)
    private Long recetaId;

    public ReservaReceta() {}

    public ReservaReceta(Long recetaId) {
        this.recetaId = recetaId;
    }

    public Long getId() {
        return id;
    }

    public Long getRecetaId() {
        return recetaId;
    }
}
