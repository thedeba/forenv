"""Basic example of using forenv"""

from forenv import load_env, get_env, set_env, validate_env

def main():
    # Load environment variables from .env file
    load_env('.env', required_vars=['DATABASE_URL', 'API_KEY'])
    
    # Get environment variables
    db_url = get_env('DATABASE_URL')
    api_key = get_env('API_KEY')
    debug = get_env('DEBUG', 'False')
    
    print(f"Database URL: {db_url}")
    print(f"API Key: {api_key[:10]}...")
    print(f"Debug mode: {debug}")
    
    # Set a new environment variable
    set_env('APP_VERSION', '1.0.0')
    
    # Validate environment variables
    schema = {
        'DATABASE_URL': {'type': 'url'},
        'API_KEY': {'min_length': 20, 'max_length': 100},
        'DEBUG': {'choices': ['True', 'False', 'true', 'false']}
    }
    
    errors = validate_env({
        'DATABASE_URL': db_url,
        'API_KEY': api_key,
        'DEBUG': debug
    }, schema)
    
    if errors:
        print(f"Validation errors: {errors}")
    else:
        print("All variables validated successfully!")

if __name__ == '__main__':
    main()