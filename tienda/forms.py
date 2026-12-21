import re

from django import forms
from django.core.validators import MaxValueValidator, MinValueValidator

from .models import Pedido

SOLO_LETRAS = re.compile(r"[A-Za-zÁÉÍÓÚÜÑáéíóúüñ' ]{2,}")
CELULAR_EC = re.compile(r"09\d{8}")   # celulares de Ecuador: 09 + 8 dígitos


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
            "nombre": forms.TextInput(attrs={"placeholder": "Nombre y apellido", "autocomplete": "name"}),
            "telefono": forms.TextInput(attrs={"placeholder": "09XXXXXXXX", "inputmode": "tel", "maxlength": "13", "autocomplete": "tel"}),
            "correo": forms.EmailInput(attrs={"placeholder": "tucorreo@ejemplo.com", "autocomplete": "email"}),
            "provincia": forms.TextInput(attrs={"placeholder": "El Oro"}),
            "ciudad": forms.TextInput(attrs={"placeholder": "Machala"}),
        }

    def clean_nombre(self):
        nombre = " ".join(self.cleaned_data["nombre"].split())  # quita espacios dobles
        if not SOLO_LETRAS.fullmatch(nombre):
            raise forms.ValidationError("Usa solo letras y espacios.")
        if len(nombre.split()) < 2:
            raise forms.ValidationError("Escribe tu nombre y apellido.")
        return nombre.title()

    def clean_telefono(self):
        telefono = "".join(c for c in self.cleaned_data["telefono"] if c.isdigit())
        if telefono.startswith("593"):          # +593 99 123 4567 -> 0991234567
            telefono = "0" + telefono[3:]
        if not CELULAR_EC.fullmatch(telefono):
            raise forms.ValidationError("Escribe un celular de Ecuador de 10 dígitos, por ejemplo 0991234567.")
        return telefono

    def clean_correo(self):
        return self.cleaned_data["correo"].strip().lower()

    def _texto(self, campo):
        valor = " ".join(self.cleaned_data.get(campo, "").split())
        if valor and not SOLO_LETRAS.fullmatch(valor):
            raise forms.ValidationError("Usa solo letras y espacios.")
        return valor.title()

    def clean_provincia(self):
        return self._texto("provincia")

    def clean_ciudad(self):
        return self._texto("ciudad")

    def clean(self):
        datos = super().clean()
        # Si es envío a domicilio, la dirección es obligatoria
        if datos.get("metodo_entrega") == "domicilio":
            for campo in ("provincia", "ciudad", "direccion"):
                if not datos.get(campo):
                    self.add_error(campo, "Obligatorio para envío a domicilio.")
        return datos
