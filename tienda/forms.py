from django import forms
from django.core.validators import MaxValueValidator, MinValueValidator


class MedidasForm(forms.Form):
    """Formulario del probador. El campo 'medida' cambia de nombre y límites según el producto
    (pecho, cintura, mano...). Eso se configura en la vista con configurar()."""

    estatura = forms.DecimalField(label="Estatura (cm)", min_value=120, max_value=220,
                                  decimal_places=1, required=False)
    peso = forms.DecimalField(label="Peso (kg)", min_value=30, max_value=200,
                              decimal_places=1, required=False)
    medida = forms.DecimalField(label="Medida (cm)", decimal_places=1)
    consentimiento = forms.BooleanField(
        label="Autorizo guardar mis medidas en este navegador para probar otros productos. "
              "Puedo borrarlas cuando quiera.",
        error_messages={"required": "Necesitamos tu autorización para usar tus medidas."},
    )

    def configurar(self, etiqueta, minimo, maximo):
        campo = self.fields["medida"]
        campo.label = f"{etiqueta} (cm)"
        campo.min_value, campo.max_value = minimo, maximo
        campo.validators = [MinValueValidator(minimo), MaxValueValidator(maximo)]
        campo.widget.attrs.update({"min": minimo, "max": maximo, "step": "0.5"})
