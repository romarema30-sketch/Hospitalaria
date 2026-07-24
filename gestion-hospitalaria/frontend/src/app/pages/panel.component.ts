import { Component, OnInit, inject, signal } from '@angular/core';
import { CommonModule } from '@angular/common';
import { ApiService, Indicadores } from '../core/api.service';

@Component({
  selector: 'app-panel',
  standalone: true,
  imports: [CommonModule],
  template: `
    <h1>Indicadores de direccion</h1>
    <div class="aviso" *ngIf="error()">{{ error() }}</div>

    <div class="grid" *ngIf="datos() as d">
      <div class="tarjeta"><div class="metrica">{{ d.citas_totales }}</div><div class="metrica-nombre">Citas registradas</div></div>
      <div class="tarjeta"><div class="metrica">{{ d.citas_atendidas }}</div><div class="metrica-nombre">Citas atendidas</div></div>
      <div class="tarjeta"><div class="metrica">{{ d.tasa_ausentismo_pct }}%</div><div class="metrica-nombre">Ausentismo</div></div>
      <div class="tarjeta"><div class="metrica">Q{{ d.ingresos_mes_actual | number:'1.2-2' }}</div><div class="metrica-nombre">Ingresos del mes</div></div>
      <div class="tarjeta"><div class="metrica">Q{{ d.cartera_pendiente | number:'1.2-2' }}</div><div class="metrica-nombre">Cartera pendiente</div></div>
      <div class="tarjeta"><div class="metrica">{{ d.resultados_criticos }}</div><div class="metrica-nombre">Resultados criticos</div></div>
      <div class="tarjeta"><div class="metrica">{{ d.medicamentos_bajo_minimo }}</div><div class="metrica-nombre">Medicamentos bajo minimo</div></div>
      <div class="tarjeta"><div class="metrica">{{ d.eventos_bitacora }}</div><div class="metrica-nombre">Eventos en bitacora</div></div>
    </div>

    <div class="tarjeta" *ngIf="ingresos().length">
      <h2>Ingresos por mes ({{ anio }})</h2>
      <table>
        <thead><tr><th>Mes</th><th>Facturas</th><th>Total</th></tr></thead>
        <tbody>
          <tr *ngFor="let f of ingresos()">
            <td>{{ meses[f.mes - 1] }}</td><td>{{ f.facturas }}</td><td>Q{{ f.total | number:'1.2-2' }}</td>
          </tr>
        </tbody>
      </table>
    </div>
  `
})
export class PanelComponent implements OnInit {
  private api = inject(ApiService);
  datos = signal<Indicadores | null>(null);
  ingresos = signal<any[]>([]);
  error = signal('');
  anio = new Date().getFullYear();
  meses = ['Enero', 'Febrero', 'Marzo', 'Abril', 'Mayo', 'Junio', 'Julio',
           'Agosto', 'Septiembre', 'Octubre', 'Noviembre', 'Diciembre'];

  ngOnInit(): void {
    this.api.indicadores().subscribe({
      next: d => this.datos.set(d),
      error: () => this.error.set('Los indicadores solo estan disponibles para el rol administrador.')
    });
    this.api.ingresos(this.anio).subscribe({ next: r => this.ingresos.set(r), error: () => {} });
  }
}
