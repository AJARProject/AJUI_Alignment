//%attributes = {"invisible":true}
// Positionne (et affiche) un objet du formulaire FlexDemo avec un rectangle {left; top; right; bottom}, ou le masque.
#DECLARE($name : Text; $rect : Object; $visible : Boolean)

OBJECT SET VISIBLE(*; $name; $visible)
If ($visible)
	OBJECT SET COORDINATES(*; $name; Round($rect.left; 0); Round($rect.top; 0); Round($rect.right; 0); Round($rect.bottom; 0))
End if 
