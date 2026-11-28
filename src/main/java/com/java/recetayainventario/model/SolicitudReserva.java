package com.java.recetayainventario.model;

import java.util.List;

public record SolicitudReserva(
    String eventoId,
    Long recetaId,
    Long sucursalId,
    List<Medicamento> medicamentos
) {
    public record Medicamento(
        Long medicamentoId,
        Integer cantidad
    ) {}
}
