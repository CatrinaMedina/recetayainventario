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

    @Column(nullable = false, columnDefinition = "boolean default false")
    private boolean dispensada;

    public ReservaReceta() {}

    public ReservaReceta(Long recetaId) {
        this.recetaId = recetaId;
    }

    public Long getId() {
        return id;
    }

    public boolean isDispensada() {
        return dispensada;
    }

    public void setDispensada(boolean dispensada) {
        this.dispensada = dispensada;
    }

    public Long getRecetaId() {
        return recetaId;
    }
}
