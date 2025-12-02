import { Injectable, inject } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';
import { environment } from '@environments/environment';

import { 
    ProductoEducativo, 
    ProductoEducativoCreate, 
    ProductoEducativoUpdate, 
    ProductoEducativoWithDetails 
} from '@shared/interfaces/producto-educativo.interface';

@Injectable({
    providedIn: 'root'
})
export class ProductoEducativoService {
    private http = inject(HttpClient);
    // ✅ CORRECCIÓN CLAVE: Definir el prefijo con la barra final para consistencia del backend
    private baseUrl = `${environment.apiUrl}/admin/productos-educativos/`; 

    getAll(): Observable<ProductoEducativo[]> {
        // La ruta final es: /api/v1/admin/productos-educativos/
        return this.http.get<ProductoEducativo[]>(this.baseUrl);
    }

    getAllProductosWithDetails(): Observable<ProductoEducativoWithDetails[]> {
        // Solución para evitar caché:
        const params = { v: new Date().getTime() };
        
        // La ruta final es: /api/v1/admin/productos-educativos/with-details
        return this.http.get<ProductoEducativoWithDetails[]>(`${this.baseUrl}with-details`, { params });
    }

    // ✅ CORRECCIÓN: Implementación del método getById
    getById(id: number): Observable<ProductoEducativoWithDetails> {
        const params = { v: new Date().getTime() };
        // La ruta final es: /api/v1/admin/productos-educativos/{id}
        return this.http.get<ProductoEducativoWithDetails>(`${this.baseUrl}${id}`, { params });
    }

    create(producto: ProductoEducativoCreate): Observable<ProductoEducativo> {
        // La ruta final es: /api/v1/admin/productos-educativos/
        return this.http.post<ProductoEducativo>(this.baseUrl, producto);
    }

    update(id: number, producto: ProductoEducativoUpdate): Observable<ProductoEducativo> {
        // La ruta final es: /api/v1/admin/productos-educativos/{id}
        return this.http.put<ProductoEducativo>(`${this.baseUrl}${id}`, producto);
    }

    delete(id: number): Observable<void> {
        // La ruta final es: /api/v1/admin/productos-educativos/{id}
        return this.http.delete<void>(`${this.baseUrl}${id}`);
    }
    
    uploadParticipants(id: number, file: File): Observable<any> {
        const formData = new FormData();
        formData.append('file', file);
        // La ruta final es: /api/v1/admin/productos-educativos/{id}/upload-participantes
        return this.http.post(`${this.baseUrl}${id}/upload-participantes`, formData);
    }
}