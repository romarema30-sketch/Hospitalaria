import { Component, OnInit, inject, signal } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { ApiService, Paciente } from '../core/api.service';

@Component({
  selector: 'app-pacientes',
  standalone: true,
  imports: [CommonModule, FormsModule],
  template: `
    <h1>Pacientes</h1>
    <div class="aviso" *ngIf="error()">{{ error() }}</div>
    <div class="aviso ok" *ngIf="ok()">{{ ok() }}</div>

    <div class="tarjeta">
      <h2>Registrar paciente</h2>
      <div class="grid">
        <div class="campo"><label for="n">Nombre completo</label><input id="n" [(ngModel)]="nuevo.nombre"></div>
        <div class="campo"><label for="f">Fecha de nacimiento</label><input id="f" type="date" [(ngModel)]="nuevo.fecha_nacimiento"></div>
        <div class="campo"><label for="i">Identificacion (DPI)</label><input id="i" [(ngModel)]="nuevo.identificacion"></div>
        <div class="campo"><label for="c">Correo o telefono</label><input id="c" [(ngModel)]="nuevo.contacto"></div>
        <div class="campo"><label for="r">Responsable legal (id, solo menores)</label><input id="r" type="number" [(ngModel)]="nuevo.responsable_legal_id"></div>
      </div>
      <button (click)="guardar()">Registrar paciente</button>
    </div>

    <div class="tarjeta">
      <h2>Listado</h2>
      <table>
        <thead><tr><th>Id</th><th>Nombre</th><th>Nacimiento</th><th>Identificacion</th><th>Contacto</th><th>Condicion</th></tr></thead>
        <tbody>
          <tr *ngFor="let p of lista()">
            <td>{{ p.id }}</td><td>{{ p.nombre }}</td><td>{{ p.fecha_nacimiento }}</td>
            <td>{{ p.identificacion }}</td><td>{{ p.contacto }}</td>
            <td><span class="etiqueta" [class.alerta]="p.es_menor">{{ p.es_menor ? 'Menor de edad' : 'Mayor de edad' }}</span></td>
          </tr>
        </tbody>
      </table>
    </div>
  `
})
export class PacientesComponent implements OnInit {
  private api = inject(ApiService);
  lista = signal<Paciente[]>([]);
  error = signal(''); ok = signal('');
  nuevo: any = { nombre: '', fecha_nacimiento: '', identificacion: '', contacto: '', responsable_legal_id: null };

  ngOnInit(): void { this.cargar(); }

  cargar(): void {
    this.api.pacientes().subscribe({
      next: r => this.lista.set(r),
      error: e => this.error.set(e.error?.detail ?? 'No fue posible cargar los pacientes')
    });
  }

  guardar(): void {
    this.error.set(''); this.ok.set('');
    const datos = { ...this.nuevo, responsable_legal_id: this.nuevo.responsable_legal_id || null };
    this.api.crearPaciente(datos).subscribe({
      next: () => {
        this.ok.set('Paciente registrado');
        this.nuevo = { nombre: '', fecha_nacimiento: '', identificacion: '', contacto: '', responsable_legal_id: null };
        this.cargar();
      },
      error: e => this.error.set(e.error?.detail ?? 'No se pudo registrar')
    });
  }
}
