package com.example.minipedidos;

import com.example.minipedidos.entity.PedidoEntity;
import com.example.minipedidos.repository.PedidoRepository;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.webmvc.test.autoconfigure.AutoConfigureMockMvc;
import org.springframework.http.MediaType;
import org.springframework.security.oauth2.jwt.JwtDecoder;
import org.springframework.test.context.ActiveProfiles;
import org.springframework.test.context.bean.override.mockito.MockitoBean;
import org.springframework.test.web.servlet.MockMvc;

import java.math.BigDecimal;
import java.time.LocalDate;

import static org.assertj.core.api.Assertions.assertThat;
import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestPostProcessors.jwt;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.*;

/**
 * Pruebas automatizadas EFT:
 * 1. Verifica persistencia CRUD en base de datos mediante JPA (PedidoRepository).
 * 2. Verifica endpoint publico de salud (/api/public/health -> 200 OK).
 * 3. Verifica rechazo de peticiones sin JWT en /api/pedidos (-> 401 Unauthorized).
 * 4. Verifica aceptacion de peticiones con JWT valido de AWS Cognito (-> 200 OK / 201 Created).
 */
@SpringBootTest
@AutoConfigureMockMvc
@ActiveProfiles("test")
class MiniPedidosApplicationTests {

    @Autowired
    private MockMvc mockMvc;

    @Autowired
    private PedidoRepository pedidoRepository;

    @MockitoBean
    private JwtDecoder jwtDecoder;

    @Test
    void endpointPublicoHealthDebeResponder200() throws Exception {
        mockMvc.perform(get("/api/public/health"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.status").value("UP"));
    }

    @Test
    void apiPedidosSinJwtDebeRechazarCon401() throws Exception {
        mockMvc.perform(get("/api/pedidos"))
                .andExpect(status().isUnauthorized())
                .andExpect(jsonPath("$.error").value("UNAUTHORIZED"));
    }

    @Test
    void apiPedidosConJwtValidoDebeListarPedidos() throws Exception {
        mockMvc.perform(get("/api/pedidos")
                        .with(jwt().jwt(j -> j.claim("email", "admin@pedidos.com"))))
                .andExpect(status().isOk())
                .andExpect(content().contentTypeCompatibleWith(MediaType.APPLICATION_JSON));
    }

    @Test
    void repositorioJpaDebeGuardarYConsultarPedido() {
        PedidoEntity nuevo = new PedidoEntity(
                "PED-TEST-01", "Servidor Cloud Test", 2, new BigDecimal("500.00"),
                "Cliente Prueba", "Pendiente", LocalDate.now().plusDays(1),
                LocalDate.now().plusDays(5), "tester@duoc.cl"
        );
        PedidoEntity guardado = pedidoRepository.save(nuevo);
        assertThat(guardado.getId()).isNotNull();
        assertThat(pedidoRepository.findByCodigo("PED-TEST-01")).isPresent();
    }
}
