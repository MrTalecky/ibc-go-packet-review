package v2

import (
	"bytes"
	"errors"
	"strings"
	"testing"

	sdk "github.com/cosmos/cosmos-sdk/types"
	"github.com/cosmos/ibc-go/v11/modules/apps/transfer/types"
	classic "github.com/cosmos/ibc-go/v11/modules/core/04-channel/types"
	channel "github.com/cosmos/ibc-go/v11/modules/core/04-channel/v2/types"
	ibcerr "github.com/cosmos/ibc-go/v11/modules/core/errors"
)

func TestReviewAckRoundTrip(t *testing.T) {
	ack := classic.NewResultAcknowledgement([]byte{1})
	canonical := ack.Acknowledgement()
	padded := append([]byte(" "), canonical...)
	var decoded classic.Acknowledgement
	if err := types.ModuleCdc.UnmarshalJSON(padded, &decoded); err != nil {
		t.Fatal(err)
	}
	if !decoded.Success() || !bytes.Equal(types.ModuleCdc.MustMarshalJSON(&decoded), canonical) {
		t.Fatal("fixture must decode as success and lose its padding")
	}
	// Deliberately malformed JSON stops the control before keeper access.
	payload := channel.Payload{Version: types.V1, Encoding: types.EncodingJSON, Value: []byte("{")}
	check := func(raw []byte) error {
		return (IBCModule{}).OnAcknowledgementPacket(sdk.Context{}, "a", "b", 1, raw, payload, nil)
	}
	downstream := check(canonical)
	if downstream == nil || !strings.Contains(downstream.Error(), "transfer packet data") {
		t.Fatalf("invalid control: %v", downstream)
	}
	if err := check(padded); !errors.Is(err, ibcerr.ErrInvalidType) || !strings.Contains(err.Error(), "acknowledgement did not marshal to expected bytes") {
		t.Fatalf("expected byte mismatch before payload decoding, got %v", err)
	}
}
