#!/usr/bin/env python3
"""
Populate the error database with the errors we just fixed in the Systems project
"""

from error_tracker import ErrorTracker

def populate_systems_errors():
    with ErrorTracker() as tracker:
        # Add the Systems project
        project_name = "Systems"
        project_path = "/Users/hossamhassan/StudioProjects/Systems"

        print(f"Populating errors for {project_name}...")

        # Error 1: Navigation Issue
        error1_id = tracker.add_error(
            project_name=project_name,
            error_type="build",
            category="navigation",
            title="Empty NavHost implementation causing compilation issues",
            description="The AppNavigation.kt file had navigation imports but an empty function body. "
                       "Missing NavHost implementation with composable routes.",
            error_message="Navigation dependencies declared but not properly used",
            file_path="app/src/main/java/com/letsgotoperfection/systems/navigation/AppNavigation.kt",
            line_number=9,
            module="app",
            severity="high",
            gradle_version="8.13.0",
            kotlin_version="2.2.20",
            agp_version="8.13.0",
            os_info="macOS 14.6.0",
            tags=["navigation", "compose", "jetpack"]
        )

        tracker.add_search_pattern(
            error1_id,
            "AppNavigation.*empty function",
            "symptom",
            90
        )

        tracker.add_fix(
            error_id=error1_id,
            description="Added NavHost implementation with placeholder home screen route",
            fix_type="code_change",
            files_modified=["app/src/main/java/com/letsgotoperfection/systems/navigation/AppNavigation.kt"],
            code_before="""@Composable
fun AppNavigation(navController: NavHostController = rememberNavController()) {

}""",
            code_after="""@Composable
fun AppNavigation(navController: NavHostController = rememberNavController()) {
    NavHost(
        navController = navController,
        startDestination = "home"
    ) {
        composable("home") {
            // Placeholder for home screen
            // Add your screen composables here
        }
    }
}""",
            tested=True,
            verified=True,
            worked=True,
            applied_by="claude",
            notes="Added missing NavHost and composable imports. Created basic navigation structure with home route."
        )

        print(f"  ✓ Added Error #{error1_id}: Navigation Issue")

        # Error 2: Java Version Mismatch
        error2_id = tracker.add_error(
            project_name=project_name,
            error_type="build",
            category="gradle",
            title="Java version mismatch - AGP 8.13.0 requires Java 17+",
            description="Android Gradle Plugin 8.13.0 requires Java 17 to run but Java 11 was being used. "
                       "JAVA_HOME was set to invalid directory pointing to Android Studio's old JBR.",
            error_message="Android Gradle plugin requires Java 17 to run. You are currently using Java 11.",
            stack_trace="org.gradle.api.plugins.InvalidPluginException: An exception occurred applying plugin request [id: 'com.android.application', version: '8.13.0']",
            file_path="gradle.properties",
            module="root",
            severity="critical",
            gradle_version="8.13.0",
            java_version="11.0.24",
            kotlin_version="2.2.20",
            agp_version="8.13.0",
            os_info="macOS 14.6.0",
            tags=["gradle", "java", "configuration", "build-error"]
        )

        tracker.add_search_pattern(
            error2_id,
            "Android Gradle plugin requires Java 17",
            "error_message",
            100
        )

        tracker.add_search_pattern(
            error2_id,
            "JAVA_HOME.*invalid directory",
            "error_message",
            95
        )

        tracker.add_fix(
            error_id=error2_id,
            description="Configured Gradle to use Android Studio 2's bundled JDK (Java 21) via gradle.properties",
            fix_type="configuration",
            files_modified=["gradle.properties"],
            code_before="org.gradle.jvmargs=-Xmx2048m -Dfile.encoding=UTF-8",
            code_after="""org.gradle.jvmargs=-Xmx2048m -Dfile.encoding=UTF-8
# Use Android Studio's bundled JDK (Java 21) for Gradle
org.gradle.java.home=/Applications/Android Studio 2.app/Contents/jbr/Contents/Home""",
            config_changes={
                "gradle.properties": {
                    "added": "org.gradle.java.home=/Applications/Android Studio 2.app/Contents/jbr/Contents/Home"
                }
            },
            tested=True,
            verified=True,
            worked=True,
            applied_by="claude",
            notes="Located Android Studio 2's JBR which has Java 21. Added org.gradle.java.home property to gradle.properties. "
                 "Required unsetting JAVA_HOME environment variable first."
        )

        print(f"  ✓ Added Error #{error2_id}: Java Version Mismatch")

        # Error 3: Incorrect Hilt Navigation Dependency
        error3_id = tracker.add_error(
            project_name=project_name,
            error_type="build",
            category="dependency",
            title="Incorrect Hilt Navigation Compose dependency group",
            description="Using wrong dependency group for hilt-navigation-compose. "
                       "It should be androidx.hilt, not com.google.dagger.",
            error_message="Could not find com.google.dagger:hilt-navigation-compose:2.57.2",
            file_path="gradle/libs.versions.toml",
            line_number=46,
            module="app",
            severity="high",
            gradle_version="8.13.0",
            kotlin_version="2.2.20",
            agp_version="8.13.0",
            os_info="macOS 14.6.0",
            tags=["dependency", "hilt", "navigation", "gradle"]
        )

        tracker.add_search_pattern(
            error3_id,
            "Could not find.*hilt-navigation-compose",
            "error_message",
            100
        )

        tracker.add_search_pattern(
            error3_id,
            "com.google.dagger:hilt-navigation-compose",
            "symptom",
            95
        )

        tracker.add_fix(
            error_id=error3_id,
            description="Changed hilt-navigation dependency from com.google.dagger to androidx.hilt with correct version",
            fix_type="dependency_update",
            files_modified=["gradle/libs.versions.toml"],
            dependencies_changed={
                "before": {
                    "group": "com.google.dagger",
                    "name": "hilt-navigation-compose",
                    "version": "2.57.2"
                },
                "after": {
                    "group": "androidx.hilt",
                    "name": "hilt-navigation-compose",
                    "version": "1.2.0"
                }
            },
            code_before="""hilt = "2.57.2"
...
hilt-navigation = {group ="com.google.dagger", name ="hilt-navigation-compose", version.ref="hilt"}""",
            code_after="""hilt = "2.57.2"
hiltNavigation = "1.2.0"
...
hilt-navigation = {group ="androidx.hilt", name ="hilt-navigation-compose", version.ref="hiltNavigation"}""",
            tested=True,
            verified=True,
            worked=True,
            applied_by="claude",
            documentation_url="https://developer.android.com/jetpack/androidx/releases/hilt",
            notes="Hilt Navigation Compose is part of AndroidX Hilt, not Dagger Hilt. Uses separate version number (1.2.0)."
        )

        print(f"  ✓ Added Error #{error3_id}: Hilt Dependency Issue")

        # Show statistics
        stats = tracker.get_stats(project_name)
        print(f"\n✓ Database populated successfully!")
        print(f"\nCurrent Statistics for {project_name}:")
        print(f"  Total Errors: {stats['total_errors']}")
        print(f"  Fixed: {stats['fixed_errors']}")
        print(f"  Open: {stats['open_errors']}")


if __name__ == '__main__':
    populate_systems_errors()
