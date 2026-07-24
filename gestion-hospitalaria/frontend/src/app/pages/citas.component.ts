import { Component, OnInit, inject, signal } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { ApiService, Cita, Paciente } from '../core/api.service';

@Component({
  selector: 'app-citas',
  standalone: true,
  imports: [CommonModule, FormsModule],
  template: `
    <h1>Citas medicas</h1>
    <div class="aviso" *ngIf="error()">{{ error() }}</div>
    <div class="aviso ok" *ngIf="ok()">{{ ok() }}</div>

    <div class="tarjeta">
      <h2>Agendar</h2>
      <div class="grid">
        <div class="campo">
          <label for="p">Paciente</label>
          <select id="p" [(ngModel)]="nueva.paciente_id">
            <option [ngValue]="null">Seleccione</option>
            <option *ngFor="let p of pacientes()" [ngValue]="p.id">{{ p.nombre }}</option>
          </select>
        </div>
        <div class="campo">
          <label for="m">Especialista</label>
          <select id="m" [(ngModel)]="nueva.medico_id">
            <option [ngValue]="null">Seleccione</option>
            <option *ngFor="let m of medicos()" [ngValue]="m.id">{{ m.nombre }} - {{ m.especialidad }}</option>
          </select>
        </div>
        <div class="campo">
          <label for="fh">Fecha y hora</label>
          <input id="fh" type="datetime-local" [(ngModel)]="nueva.fecha_hora">
        </div>
        <div class="campo">
          <label for="ca">Canal</label>
          <select id="ca" [(ngModel)]="nueva.canal"><option value="web">Web</option><option value="movil">Movil</option></select>
        </div>
      </div>
      <button (click)="agendar()">Agendar cita</button>
    </div>

    <div class="tarjeta">
      <h2>Agenda</h2>
      <table>
        <thead><tr><th>Id</th><th>Paciente</th><th>Especialista</th><th>Fecha y hora</th><th>Estado</th><th>Accion</th></tr></thead>
        <tbody>
          <tr *ngFor="let c of citas()">
            <td>{{ c.id }}</td>
            <td>{{ nombrePaciente(c.paciente_id) }}</td>
            <td>{{ nombreMedico(c.medico_id) }}</td>
            <td>{{ c.fecha_hora | date:'dd/MM/yyyy HH:mm' }}</td>
            <td><span class="etiqueta" [class.alerta]="c.estado === 'cancelada'">{{ c.estado }}</span></td>
            <td>
              <button class="secundario" (click)="cambiar(c, 'confirmada')">Confirmar</button>
              <button class="secundario" (click)="cambiar(c, 'cancelada')">Cancelar</button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  `,
  styles: [`td button { padding: .3rem .6rem; font-size: .8rem; margin-right: .3rem; }`]
})
export class CitasComponent implements OnInit {
  private api = inject(ApiService);
  citas = signal<Cita[]>([]);
  pacientes = signal<Paciente[]>([]);
  medicos = signal<any[]>([]);
  error = signal(''); ok = signal('');
  nueva: any = { paciente_id: null, medico_id: null, fecha_hora: '', canal: 'web' };

  ngOnInit(): void {
    this.cargar();
    this.api.pacientes().subscribe({ next: r => this.pacientes.set(r), error: () => {} });
    this.api.medicos().subscribe({ next: r => this.medicos.set(r), error: () => {} });
  }

  cargar(): void {
    this.api.citas().subscribe({ next: r => this.citas.set(r), error: () => {} });
  }

  nombrePaciente(id: number): string {
    return this.pacientes().find(p => p.id === id)?.nombre ?? `#${id}`;
  }
  nombreMedico(id: number): string {
    return this.medicos().find(m => m.id === id)?.nombre ?? `#${id}`;
  }

  agendar(): void {
    this.error.set(''); this.ok.set('');
    this.api.agendarCita(this.nueva).subscribe({
      next: () => { this.ok.set('Cita agendada. Se envio la confirmacion al paciente.'); this.cargar(); },
      error: e => this.error.set(e.error?.detail ?? 'No se pudo agendar la cita')
    });
  }

  cambiar(c: Cita, estado: string): void {
    this.api.cambiarEstadoCita(c.id, estado).subscribe({
      next: () => this.cargar(),
      error: e => this.error.set(e.error?.detail ?? 'No se pudo actualizar la cita')
    });
  }
}
