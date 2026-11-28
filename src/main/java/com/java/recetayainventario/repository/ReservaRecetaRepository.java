package com.java.recetayainventario.repository;

import com.java.recetayainventario.model.ReservaReceta;
import org.springframework.data.jpa.repository.JpaRepository;

public interface ReservaRecetaRepository
        extends JpaRepository<ReservaReceta, Long> {

    boolean existsByRecetaId(Long recetaId);

    java.util.Optional<ReservaReceta> findByRecetaId(Long recetaId);
}
