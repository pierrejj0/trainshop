from django import forms
from django.core.validators import MaxValueValidator, MinValueValidator

from .models import Pedido


class MedidasForm(forms.Form):
    """Formulario del probador. El campo 'medida' cambia de nombre y límites según el producto
    (pecho, cintura, mano...). Eso se configura en la vista con configurar()."""

    estatura = forms.DecimalField(label="Estatura (cm)", min_value=120, max_value=220,
                                  decimal_places=1, required=False)
    peso = forms.DecimalField(label="Peso (kg)", min_value=30, max_value=200,
                              decimal_places=1, required=False)
    medida = forms.DecimalField(label="Medida (cm)", decimal_places=1)
    # Opcional: la talla se calcula igual; solo se GUARDAN las medidas si el cliente lo autoriza
    guardar = forms.BooleanField(
        label="Guardar mis medidas en este navegador para probar otros productos "
              "(puedes borrarlas cuando quieras).",
        required=False,
    )

    def configurar(self, etiqueta, minimo, maximo):
        campo = self.fields["medida"]
        campo.label = f"{etiqueta} (cm)"
        campo.min_value, campo.max_value = minimo, maximo
        campo.validators = [MinValueValidator(minimo), MaxValueValidator(maximo)]
        campo.widget.attrs.update({"min": minimo, "max": maximo, "step": "0.5"})


class CheckoutForm(forms.ModelForm):
    """Datos del cliente y de entrega al finalizar la compra."""

    class Meta:
        model = Pedido
        fields = [
            "nombre", "telefono", "correo",
            "metodo_entrega", "provincia", "ciudad", "sector", "direccion", "referencia",
            "metodo_pago", "notas",
        ]
        widgets = {
            "metodo_entrega": forms.RadioSelect,
            "metodo_pago": forms.RadioSelect,
            "notas": forms.Textarea(attrs={"rows": 2, "placeholder": "Ej: entregar después de las 5 pm"}),
            "telefono": forms.TextInput(attrs={"placeholder": "09XXXXXXXX", "inputmode": "tel"}),
            "provincia": forms.TextInput(attrs={"placeholder": "El Oro"}),
            "ciudad": forms.TextInput(attrs={"placeholder": "Machala"}),
        }

    def clean_telefono(self):
        telefono = "".join(c for c in self.cleaned_data["telefono"] if c.isdigit())
        if len(telefono) < 9:
            raise forms.ValidationError("Escribe un número válido, por ejemplo 0991234567.")
        return telefono

    def clean(self):
        datos = super().clean()
        # Si es envío a domicilio, la dirección es obligatoria
        if datos.get("metodo_entrega") == "domicilio":
            for campo in ("provincia", "ciudad", "direccion"):
                if not datos.get(campo):
                    self.add_error(campo, "Obligatorio para envío a domicilio.")
        return datos
