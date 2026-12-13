package v2

import (
	"errors"
	"testing"

	sdk "github.com/cosmos/cosmos-sdk/types"
	channel "github.com/cosmos/ibc-go/v11/modules/core/04-channel/v2/types"
	"github.com/cosmos/ibc-go/v11/modules/core/api"
)

type timeoutProbe struct {
	api.IBCModule
	appErr error
	calls  string
}

func (p *timeoutProbe) OnTimeoutPacket(sdk.Context, string, string, uint64, channel.Payload, sdk.AccAddress) error {
	p.calls += "timeout"
	return p.appErr
}

func (p *timeoutProbe) UnmarshalPacketData(channel.Payload) (any, error) {
	p.calls += "/decode"
	return nil, errors.New("optional decoder failed")
}

func TestReviewTimeoutDecoder(t *testing.T) {
	for _, appErr := range []error{nil, errors.New("app failed")} {
		probe := &timeoutProbe{appErr: appErr}
		mw := IBCMiddleware{app: probe}
		err := mw.OnTimeoutPacket(sdk.Context{}, "a", "b", 1, channel.Payload{}, nil)
		want := "timeout/decode"
		if appErr != nil {
			want = "timeout"
		}
		if !errors.Is(err, appErr) || probe.calls != want {
			t.Fatalf("want %s and %v, got %s and %v", want, appErr, probe.calls, err)
		}
	}
}
