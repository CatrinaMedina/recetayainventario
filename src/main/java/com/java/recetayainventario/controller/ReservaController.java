package com.java.recetayainventario.controller;

import com.java.recetayainventario.model.SolicitudReserva;
import com.java.recetayainventario.service.InventarioService;

import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/interno/inventario")
public class ReservaController {

    private final InventarioService inventarioService;

    public ReservaController(
        InventarioService inventarioService
    ) {
        this.inventarioService = inventarioService;
    }

    @PostMapping("/dispensaciones")
    public ResponseEntity<Void> dispensar(
        @RequestBody SolicitudReserva solicitud
    ) {
        inventarioService.dispensarReceta(solicitud);
        return ResponseEntity.noContent().build();
    }

    @PostMapping("/reservas")
    public ResponseEntity<Void> reservar(
        @RequestBody SolicitudReserva solicitud
    ) {
        inventarioService.reservarReceta(solicitud);
        return ResponseEntity.noContent().build();
    }
}
