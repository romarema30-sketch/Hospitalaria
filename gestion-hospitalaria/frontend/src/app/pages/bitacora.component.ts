import { Component, OnInit, inject, signal } from '@angular/core';
import { CommonModule } from '@angular/common';
import { ApiService } from '../core/api.service';

@Component({
  selector: 'app-bitacora',
  standalone: true,
  imports: [CommonModule],
  template: `
    <h1>Bitacora del sistema</h1>
    <p class="nota">Registro inalterable de las acciones realizadas por los usuarios.</p>
    <div class="aviso" *ngIf="error()">{{ error() }}</div>
    <div class="tarjeta">
      <table>
        <thead><tr><th>Fecha y hora</th><th>Usuario</th><th>Modulo</th><th>Accion</th><th>Detalle</th><th>IP</th></tr></thead>
        <tbody>
          <tr *ngFor="let b of filas()">
            <td>{{ b.fecha_hora | date:'dd/MM/yyyy HH:mm:ss' }}</td>
            <td>{{ b.usuario_id ?? '-' }}</td><td>{{ b.modulo }}</td>
            <td>{{ b.accion }}</td><td>{{ b.detalle ?? '-' }}</td><td>{{ b.ip ?? '-' }}</td>
          </tr>
        </tbody>
      </table>
    </div>
  `,
  styles: [`.nota { color: var(--tinta-suave); font-size: .88rem; }`]
})
export class BitacoraComponent implements OnInit {
  private api = inject(ApiService);
  filas = signal<any[]>([]);
  error = signal('');

  ngOnInit(): void {
    this.api.bitacora().subscribe({
      next: r => this.filas.set(r),
      error: () => this.error.set('Solo el rol administrador puede consultar la bitacora.')
    });
  }
}
