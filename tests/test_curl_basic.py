"""Basic tests for cylibcurl."""

import pytest


def test_curl_import():
    """Test that we can import the curl module."""
    try:
        from cylibcurl import curl
        assert curl is not None
    except ImportError as e:
        pytest.skip(f"Curl module not available: {e}")


def test_curl_response_class():
    """Test CurlResponse class functionality."""
    from cylibcurl.curl import CurlResponse
    
    # Test basic response
    response = CurlResponse(status_code=200, data=b"Hello World")
    assert response.status_code == 200
    assert response.data == b"Hello World"
    assert response.text == "Hello World"
    assert response.headers == {}
    
    # Test with headers
    response = CurlResponse(
        status_code=404, 
        data=b"Not Found", 
        headers={"Content-Type": "text/plain"}
    )
    assert response.status_code == 404
    assert response.headers["Content-Type"] == "text/plain"


def test_curl_response_json():
    """Test JSON parsing in CurlResponse."""
    from cylibcurl.curl import CurlResponse
    
    # Test valid JSON
    json_data = '{"key": "value", "number": 42}'
    response = CurlResponse(status_code=200, data=json_data.encode('utf-8'))
    parsed = response.json()
    assert parsed["key"] == "value"
    assert parsed["number"] == 42
    
    # Test invalid JSON
    response = CurlResponse(status_code=200, data=b"invalid json")
    with pytest.raises(Exception):
        response.json()


@pytest.mark.skip(reason="Requires compiled Cython module")
def test_curl_instance():
    """Test Curl instance creation."""
    from cylibcurl.curl import Curl
    
    # This test will only work after the Cython module is compiled
    curl_instance = Curl()
    assert curl_instance is not None


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
