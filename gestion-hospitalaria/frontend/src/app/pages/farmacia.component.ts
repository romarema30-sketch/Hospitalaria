import { Component, OnInit, inject, signal } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { ApiService, Medicamento } from '../core/api.service';

@Component({
  selector: 'app-farmacia',
  standalone: true,
  imports: [CommonModule, FormsModule],
  template: `
    <h1>Farmacia</h1>
    <div class="aviso" *ngIf="error()">{{ error() }}</div>
    <div class="aviso ok" *ngIf="ok()">{{ ok() }}</div>

    <div class="tarjeta">
      <h2>Despachar receta</h2>
      <p class="nota">Solo se despachan recetas vigentes y firmadas electronicamente.</p>
      <div class="campo" style="max-width:240px">
        <label for="r">Numero de receta</label>
        <input id="r" type="number" [(ngModel)]="recetaId">
      </div>
      <button (click)="despachar()" [disabled]="!recetaId">Despachar</button>
    </div>

    <div class="tarjeta">
      <h2>Inventario</h2>
      <table>
        <thead><tr><th>Medicamento</th><th>Existencia</th><th>Minimo</th><th>Estado</th></tr></thead>
        <tbody>
          <tr *ngFor="let m of inventario()">
            <td>{{ m.nombre }}</td><td>{{ m.stock }}</td><td>{{ m.stock_minimo }}</td>
            <td><span class="etiqueta" [class.critica]="m.bajo_minimo">
              {{ m.bajo_minimo ? 'Reabastecer' : 'Suficiente' }}</span></td>
          </tr>
        </tbody>
      </table>
    </div>
  `,
  styles: [`.nota { color: var(--tinta-suave); font-size: .85rem; margin-top: 0; }`]
})
export class FarmaciaComponent implements OnInit {
  private api = inject(ApiService);
  inventario = signal<Medicamento[]>([]);
  error = signal(''); ok = signal('');
  recetaId: number | null = null;

  ngOnInit(): void { this.cargar(); }

  cargar(): void {
    this.api.inventario().subscribe({ next: r => this.inventario.set(r), error: () => {} });
  }

  despachar(): void {
    this.error.set(''); this.ok.set('');
    this.api.despachar(this.recetaId!).subscribe({
      next: r => {
        this.ok.set('Receta despachada' + (r.alertas_stock?.length ? '. Reabastecer: ' + r.alertas_stock.join(', ') : ''));
        this.cargar();
      },
      error: e => this.error.set(e.error?.detail ?? 'No se pudo despachar')
    });
  }
}
