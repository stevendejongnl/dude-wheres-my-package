from dwmp.carriers.tracking_urls import public_tracking_url


def test_dpd_returns_tracking_url():
    url = public_tracking_url("dpd", "01234567890123456789")
    assert url == (
        "https://www.dpdgroup.com/nl/mydpd/my-parcels/incoming"
        "?parcelNumber=01234567890123456789"
    )


def test_dhl_with_postal_code():
    url = public_tracking_url("dhl", "JD000123456", "1234AB")
    assert url == "https://my.dhlecommerce.nl/home/tracktrace/JD000123456/1234AB"


def test_dhl_postal_code_normalised():
    url = public_tracking_url("dhl", "JD000123456", "1234 ab")
    assert url == "https://my.dhlecommerce.nl/home/tracktrace/JD000123456/1234AB"


def test_dhl_without_postal_code_returns_root():
    url = public_tracking_url("dhl", "JD000123456")
    assert url == "https://my.dhlecommerce.nl/"


def test_dhl_without_postal_code_explicit_none():
    url = public_tracking_url("dhl", "JD000123456", None)
    assert url == "https://my.dhlecommerce.nl/"


def test_gls_returns_tracking_url_without_postal_code():
    url = public_tracking_url("gls", "123456789")
    assert url == "https://gls-group.com/GROUP/en/parcel-tracking/?match=123456789"


def test_gls_returns_tracking_url_with_postal_code():
    url = public_tracking_url("gls", "123456789", "1234 ab")
    assert (
        url
        == "https://gls-group.com/GROUP/en/parcel-tracking/?match=123456789&postalCode=1234AB"
    )


def test_trunkrs_with_postal_code():
    url = public_tracking_url("trunkrs", "418988883", "1431RZ")
    assert url == "https://parcel.trunkrs.nl/418988883/1431RZ"


def test_trunkrs_postal_code_uppercased():
    url = public_tracking_url("trunkrs", "418988883", "1431rz")
    assert url == "https://parcel.trunkrs.nl/418988883/1431RZ"


def test_trunkrs_without_postal_code_returns_root():
    url = public_tracking_url("trunkrs", "418988883")
    assert url == "https://parcel.trunkrs.nl/"


def test_gofo_returns_tracking_url_without_pod_code():
    url = public_tracking_url("gofo", "GFNL26261188942030")
    assert url == "https://www.gofo.com/nl/tracking-results/?id=GFNL26261188942030"


def test_gofo_returns_tracking_url_with_pod_code():
    url = public_tracking_url("gofo", "GFNL26261188942030", "800157")
    assert url == (
        "https://www.gofo.com/nl/tracking-results/"
        "?id=GFNL26261188942030&needPod=true&podCode=800157"
    )


def test_dynalogic_returns_the_track_page_of_the_order():
    url = public_tracking_url("dynalogic", "2270115727")
    assert url == "https://track.mydynalogic.eu/track/login?ordernumber=2270115727&_lang=nl"


def test_amazon_returns_none():
    assert public_tracking_url("amazon", "123-456-789") is None


def test_postnl_returns_none():
    assert public_tracking_url("postnl", "3SDEVC123456789") is None


def test_browser_returns_none():
    assert public_tracking_url("browser", "anything") is None


def test_unknown_carrier_returns_none():
    assert public_tracking_url("fedex", "123") is None
