import shutil
import os

ookla_path = "/apps/DASHBOARD/FIXED_OKR2/INPUT/OOKLA"
gdf_path = "/apps/DASHBOARD/FIXED_OKR2/OUTPUT/GDF/"
output_path = "/apps/DASHBOARD/FIXED_OKR2/OUTPUT/"
input_path = "/apps/DASHBOARD/FIXED_OKR2/INPUT/"

def delete_file(file_path):
    try:
        os.remove(file_path)
        print(f"Successfully deleted: {file_path}")
    except FileNotFoundError:
        print(f"File not found: {file_path}")
    except PermissionError:
        print(f"Permission denied: {file_path}")
    except Exception as e:
        print(f"Error deleting file: {e}")

def delete_folder(dir_path):
    if os.path.exists(dir_path):
        try:
            shutil.rmtree(dir_path)  # Recursively delete the directory and its contents
            print(f"Successfully deleted: {dir_path}")
        except PermissionError:
            print(f"Permission denied: {dir_path}")
        except Exception as e:
            print(f"Error deleting directory: {e}")
    else:
        print(f"Directory not found: {dir_path}")

if __name__ == "__main__":
    delete_folder(ookla_path)
    delete_folder(gdf_path)

    # Iterate through files in the output_path
    try:
        for file in os.listdir(output_path):  # List all files in the output directory
            file_path = os.path.join(output_path, file)  # Get full path of the file
            if os.path.isfile(file_path):  # Check if it is a file
                delete_file(file_path)  # Delete the file
    except FileNotFoundError:
        print(f"Output directory not found: {output_path}")
    except PermissionError:
        print(f"Permission denied when accessing: {output_path}")
    except Exception as e:
        print(f"Error accessing output directory: {e}")
