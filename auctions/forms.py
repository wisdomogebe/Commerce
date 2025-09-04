from django import forms
from django.core.exceptions import ValidationError
from .models import Bid, Comment, Listing


# The form class for creating a new listing
class CreateListingForm(forms.ModelForm):
    class Meta:
        model = Listing
        fields = ["title", "description", "starting_bid", "image", "category"]

class BidForm(forms.ModelForm):
    class Meta:
        model = Bid
        fields = ["listing", "amount"]
        labels = {"amount": "Bid"}
        widgets = {
            "listing" : forms.HiddenInput()
        }

    def clean_amount(self):
        """ This function is used to validate whether a bid amount is greater than the starting bid and the previous bid..
        It raise the appropriate error when the bid is not. """

        listing = Listing.objects.get(id=self.cleaned_data["listing"].id)
        bids = listing.bids.all()
        amounts = []
        
        for bid in bids:
            amounts.append(bid.amount)
        # Sort the amounts list and get the highest amount
        amounts.sort(reverse=True)

        if amounts and self.cleaned_data["amount"] <= amounts[0]:
                raise ValidationError("Your bid must be greater than previous bids")

        elif self.cleaned_data["amount"] <= listing.starting_bid:
            raise ValidationError("Your bid must be greater than the starting bid")

        else:
            return self.cleaned_data["amount"]
    
    # Function to check if the bid amount is greater than the initial amount and previous bids

class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ["content"]
        labels = {"content":""}